"""Benchmark generated C++ on selected Library Checker cases.

Usage:
    python3 tests/librarychecker/bench.py [options] [problem...]

For every problem, bench_cases.json lists the cases to measure. The cases are
generated from the Library Checker problem sources (only these cases, not the
whole test set). The current transpiler is always measured; the baseline
transpiler and PyPy are measured only when requested. The variants run
round-robin (ABAB for two, ABC/BCA/CAB for three) so that a slow drift on the
runner affects all of them equally. Outputs are discarded: correctness is
covered by the Library Checker verification workflow.

For each case the median baseline / current ratio is reported when baseline is
enabled (greater than 1 means current is faster); the overall ratio is the
geometric mean of the case ratios. Without baseline, the summary shows absolute
current and PyPy times.

Summarize the per-job results with:
    python3 tests/librarychecker/bench.py --summarize <directory with summary-*.json>
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from environment import collect as collect_environment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOLUTIONS = HERE / "solutions"
DEFAULT_CASES = HERE / "bench_cases.json"
BUILD_SCRIPT = HERE / "build_competitive_transpiler.sh"
DEFAULT_BUILD = ROOT / "build" / "bench"
CXX = os.environ.get("CXX", "g++")
CASE_RE = re.compile(r"(.+)_(\d+)$")


def case_ratio(case: dict) -> float | None:
    """Return baseline/current for a case, recomputing it from the medians."""
    current = case.get("current_median")
    baseline = case.get("baseline_median")
    if (
        isinstance(current, (int, float))
        and not isinstance(current, bool)
        and isinstance(baseline, (int, float))
        and not isinstance(baseline, bool)
        and current > 0
    ):
        return baseline / current
    return case.get("ratio")


@dataclass
class ProblemResult:
    name: str
    cases: list[dict] = field(default_factory=list)
    error: str = ""

    @property
    def ratio(self) -> float | None:
        """Median baseline/current speedup over comparable cases (>1 is faster)."""
        ratios = [
            ratio
            for case in self.cases
            if (ratio := case_ratio(case)) is not None
        ]
        return statistics.median(ratios) if ratios else None

    @property
    def current_median(self) -> float | None:
        values = [
            c["current_median"]
            for c in self.cases
            if isinstance(c.get("current_median"), (int, float))
        ]
        return statistics.median(values) if values else None

    @property
    def pypy_median(self) -> float | None:
        values = [
            c["pypy_median"]
            for c in self.cases
            if isinstance(c.get("pypy_median"), (int, float))
        ]
        return statistics.median(values) if values else None


def load_cases(path: Path) -> dict[str, list[str]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"cannot read the case table: {path}: {e}") from e
    if not isinstance(data, dict) or not all(
        isinstance(k, str)
        and isinstance(v, list)
        and all(isinstance(c, str) for c in v)
        for k, v in data.items()
    ):
        raise ValueError(
            f"invalid case table format: {path} (problem name -> array of case names)"
        )
    return data


def find_problem_dir(lc_root: Path, problem: str) -> Path:
    matches = list(lc_root.glob(f"**/{problem}/info.toml"))
    if len(matches) != 1:
        raise RuntimeError(
            f"Library Checker problem is not unique: {problem} ({len(matches)} matches)"
        )
    return matches[0].parent


def raise_stack_limit() -> None:
    """Let generators recurse deeply, like competitive-verifier does."""
    if sys.platform in ("win32", "darwin"):
        return
    import resource

    try:
        _, hard = resource.getrlimit(resource.RLIMIT_STACK)
        resource.setrlimit(resource.RLIMIT_STACK, (hard, hard))
    except (OSError, ValueError):
        pass


def run_checked(
    command: list[str],
    *,
    timeout: float,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a command and keep its stderr in the error message on failure."""
    try:
        return subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            cwd=cwd,
            env=env,
            timeout=timeout,
        )
    except subprocess.CalledProcessError as e:
        detail = ((e.stderr or "") + (e.stdout or "")).strip()
        raise RuntimeError(
            f"command failed (exit code {e.returncode}): {' '.join(command)}\n{detail[-800:]}"
        ) from e


def param_line(key: str, value: object) -> str:
    if isinstance(value, bool):
        raise RuntimeError(f"bool params are not supported: {key}")
    if isinstance(value, int):
        return f"#define {key} (long long){value}"
    if isinstance(value, float):
        return f"#define {key} {value}"
    if isinstance(value, str):
        return f'#define {key} "{value}"'
    raise RuntimeError(
        f"unsupported params type: {key}: {type(value).__name__}"
    )


def prepare_problem(
    problem_dir: Path, dest: Path, lc_root: Path
) -> tuple[Path, Path]:
    """Copy the problem sources and generate params.h. Returns (src, common)."""
    src = dest / "src"
    if src.exists():
        shutil.rmtree(src)
    # Generators may include headers from the problem root (../base.hpp, hpp/).
    # Generated test data is not needed here, so skip in/ and out/.
    shutil.copytree(
        problem_dir, src, ignore=shutil.ignore_patterns("in", "out")
    )
    info = tomllib.loads(
        (problem_dir / "info.toml").read_text(encoding="utf-8")
    )
    params = info.get("params") or {}
    (src / "params.h").write_text(
        "".join(param_line(key, value) + "\n" for key, value in params.items()),
        encoding="utf-8",
    )
    return src, lc_root / "common"


def compile_gen(
    src: Path, common: Path, stem: str, dest: Path, timeout: float
) -> Path:
    exe = dest / "gen" / stem
    if exe.exists():
        return exe
    exe.parent.mkdir(parents=True, exist_ok=True)
    source = src / "gen" / f"{stem}.cpp"
    if not source.exists():
        raise RuntimeError(f"no generator: {source}")
    run_checked(
        [
            CXX,
            "-O2",
            "-std=c++17",
            "-w",
            "-I",
            str(src),
            "-I",
            str(common),
            str(source),
            "-o",
            str(exe),
        ],
        timeout=timeout,
    )
    return exe


def generate_case(
    src: Path, common: Path, case: str, dest: Path, timeout: float
) -> Path:
    """Materialize one case input from a static .in or a generator."""
    out = dest / "cases" / f"{case}.in"
    if out.exists() and out.stat().st_size > 0:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    static = src / "gen" / f"{case}.in"
    if static.exists():
        shutil.copyfile(static, out)
        return out
    match = CASE_RE.match(case)
    if not match:
        raise RuntimeError(
            f"cannot derive the generator and seed from the case name: {case}"
        )
    stem, seed = match.group(1), match.group(2)
    exe = compile_gen(src, common, stem, dest, timeout)
    # Write to a temporary file so a crashed generator does not leave a
    # truncated input that later runs would accept.
    tmp = out.with_name(out.name + ".tmp")
    with tmp.open("wb") as f:
        try:
            subprocess.run(
                [str(exe), seed],
                stdout=f,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=timeout,
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(
                f"generator failed (exit code {e.returncode}): {exe} {seed}"
            ) from e
    tmp.replace(out)
    return out


def build_solution(
    problem: str, dest: Path, transpiler_root: Path, timeout: float
) -> Path:
    """Transpile and compile one solution with the given transpiler root."""
    source = f"tests/librarychecker/solutions/{problem}.py"
    env = {**os.environ, "LC_TRANSPILER_ROOT": str(transpiler_root)}
    run_checked(
        ["bash", str(BUILD_SCRIPT), source, str(dest)],
        cwd=ROOT,
        env=env,
        timeout=timeout,
    )
    binary = dest / "a.out"
    if not binary.exists():
        raise RuntimeError(f"no build result: {binary}")
    return binary


def run_once(binary: Path, case_input: Path, timeout: float) -> float:
    """Run the binary on one input and return the wall time in seconds.

    Do not use subprocess.run(timeout=...): CPython polls for exit with a
    delay that doubles up to 50 ms, which quantizes short measurements to a
    50 ms grid (31.5, 63.5, 113.5, ... ms). Waiting in a thread avoids that;
    the timeout is enforced by the caller side of the event.
    """
    with case_input.open("rb") as f:
        return run_timed(
            [str(binary)], stdin=f, timeout=timeout, label=binary.name
        )


def run_pypy(
    command: str, solution: Path, case_input: Path, timeout: float
) -> float:
    """Run the Python solution with PyPy on one input and return the wall time."""
    env = {**os.environ, "PYTHONINTMAXSTRDIGITS": "0"}
    with case_input.open("rb") as f:
        return run_timed(
            [command, str(solution)],
            stdin=f,
            timeout=timeout,
            label=command,
            cwd=ROOT,
            env=env,
        )


def run_timed(
    command: list[str],
    stdin,
    timeout: float,
    label: str,
    cwd: Path | None = None,
    env: dict | None = None,
) -> float:
    """Run command, wait without polling, and return the elapsed seconds.

    Raises subprocess.TimeoutExpired after `timeout` seconds (the child is
    killed), and RuntimeError on a non-zero exit.
    """
    proc = subprocess.Popen(
        command,
        stdin=stdin,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=cwd,
        env=env,
    )
    done = threading.Event()
    result: dict = {}

    def waiter() -> None:
        try:
            result["returncode"] = proc.wait()
        except BaseException as e:  # surfaced below, after the timeout check
            result["error"] = e
        finally:
            done.set()

    thread = threading.Thread(target=waiter, daemon=True)
    started = time.perf_counter()
    thread.start()
    if not done.wait(timeout):
        proc.kill()
        thread.join()
        raise subprocess.TimeoutExpired(command, timeout)
    elapsed = time.perf_counter() - started
    if "error" in result:
        raise result["error"]
    if result.get("returncode") != 0:
        raise RuntimeError(f"exit code {result.get('returncode')}: {label}")
    return elapsed


def variant_order(variants: list[str], round_index: int) -> list[str]:
    """Return the execution order for one round.

    Two variants alternate (ABAB...). With three or more, rotate the start so
    that every variant occupies every position once.
    """
    if len(variants) <= 2:
        return variants[:]
    shift = round_index % len(variants)
    return variants[shift:] + variants[:shift]


def bench_problem(
    problem: str, cases: list[str], args: argparse.Namespace
) -> ProblemResult:
    result = ProblemResult(problem)
    try:
        problem_dir = find_problem_dir(args.lc_root, problem)
        info = tomllib.loads(
            (problem_dir / "info.toml").read_text(encoding="utf-8")
        )
        timeout = (
            args.timeout
            if args.timeout > 0
            else max(10.0, float(info.get("timelimit", 10.0)) * 1.5)
        )
        work = args.build_dir / problem
        src, common = prepare_problem(problem_dir, work, args.lc_root)
        current = build_solution(
            problem, work / "current", ROOT, args.build_timeout
        )
        baseline = None
        if args.baseline_root is not None:
            baseline = build_solution(
                problem,
                work / "baseline",
                args.baseline_root,
                args.build_timeout,
            )
        pypy_solution = SOLUTIONS / f"{problem}.py" if args.pypy else None
        variants = ["current"]
        if baseline is not None:
            variants.append("baseline")
        if pypy_solution is not None:
            variants.append("pypy")
        for case in cases:
            try:
                case_input = generate_case(
                    src, common, case, work, args.gen_timeout
                )
                times = {name: [] for name in variants}
                pypy_error = ""
                for round_index in range(args.pairs):
                    for name in variant_order(variants, round_index):
                        if name == "pypy" and pypy_error:
                            continue
                        try:
                            if name == "pypy":
                                assert pypy_solution is not None
                                elapsed = run_pypy(
                                    args.pypy_cmd,
                                    pypy_solution,
                                    case_input,
                                    timeout,
                                )
                            elif name == "baseline":
                                assert baseline is not None
                                elapsed = run_once(
                                    baseline, case_input, timeout
                                )
                            else:
                                elapsed = run_once(current, case_input, timeout)
                            times[name].append(elapsed)
                        except subprocess.TimeoutExpired:
                            if name == "pypy":
                                pypy_error = f"timeout ({timeout:g}s)"
                            else:
                                raise
                        except (OSError, RuntimeError) as e:
                            if name == "pypy":
                                pypy_error = f"{type(e).__name__}: {e}"
                            else:
                                raise
                current_times = times["current"]
                entry = {
                    "name": case,
                    "current": current_times,
                    "current_median": statistics.median(current_times),
                }
                if baseline is not None:
                    baseline_times = times["baseline"]
                    entry["baseline"] = baseline_times
                    entry["baseline_median"] = statistics.median(baseline_times)
                    entry["ratio"] = (
                        entry["baseline_median"] / entry["current_median"]
                        if entry["current_median"] > 0
                        else math.inf
                    )
                if pypy_solution is not None:
                    pypy_times = times["pypy"]
                    entry["pypy"] = pypy_times
                    if pypy_error:
                        entry["pypy_median"] = None
                        entry["pypy_error"] = pypy_error
                    else:
                        entry["pypy_median"] = statistics.median(pypy_times)
                result.cases.append(entry)
            except subprocess.TimeoutExpired:
                result.cases.append(
                    {"name": case, "error": f"timeout ({timeout:g}s)"}
                )
            except (OSError, RuntimeError, ValueError) as e:
                result.cases.append(
                    {"name": case, "error": f"{type(e).__name__}: {e}"}
                )
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as e:
        result.error = f"{type(e).__name__}: {e}"
    return result


def geometric_mean(values: list[float]) -> float | None:
    positive = [
        v
        for v in values
        if isinstance(v, (int, float)) and v > 0 and math.isfinite(v)
    ]
    if not positive:
        return None
    return math.exp(sum(math.log(v) for v in positive) / len(positive))


def summarize(root: Path) -> int:
    results: list[ProblemResult] = []
    errors: list[str] = []
    environments: dict[str, int] = {}
    for path in sorted(root.rglob("summary-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data.get("results", []):
            result = ProblemResult(
                item["name"], item.get("cases", []), item.get("error", "")
            )
            results.append(result)
        environment = data.get("environment")
        if isinstance(environment, dict):
            key = json.dumps(environment, sort_keys=True, ensure_ascii=False)
            environments[key] = environments.get(key, 0) + 1
        errors.extend(data.get("errors", []))
    if not environments:
        for path in sorted(root.rglob("environment*.json")):
            try:
                environment = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            key = json.dumps(environment, sort_keys=True, ensure_ascii=False)
            environments[key] = environments.get(key, 0) + 1
    if not results:
        print("no benchmark results", file=sys.stderr)
        return 1
    ratios = [
        ratio
        for r in results
        for case in r.cases
        if (ratio := case_ratio(case)) is not None
    ]
    measured = sum(
        1
        for r in results
        for case in r.cases
        if isinstance(case.get("current_median"), (int, float))
    )
    overall = geometric_mean(ratios)
    print("## Library Checker bench")
    print()
    print(f"- Problems: {len(results)}")
    if overall is not None:
        print(f"- Comparable cases: {len(ratios)}")
        print(
            f"- Overall ratio (baseline / current, geometric mean of case ratios, >1 means faster): **{overall:.2f}x**"
        )
    else:
        print(f"- Measured cases: {measured}")
        print("- No baseline comparison")
    case_errors = [
        (r.name, c) for r in results for c in r.cases if c.get("error")
    ]
    pypy_errors = [
        (r.name, c) for r in results for c in r.cases if c.get("pypy_error")
    ]
    if errors:
        print(f"- Errors: {len(errors)}")
    if case_errors:
        print(f"- Case errors: {len(case_errors)}")
    if pypy_errors:
        print(f"- PyPy errors: {len(pypy_errors)}")
    print()
    if environments:
        print("### Environment")
        print()
        print("| Jobs | Runner | VM | CPU | vCPUs | OS | g++ |")
        print("|---:|---|---|---|---:|---|---|")
        for key, count in sorted(
            environments.items(), key=lambda item: item[1], reverse=True
        ):
            environment = json.loads(key)
            runner = environment.get("provider") or "—"
            info = environment.get("runner") or {}
            if info.get("image"):
                runner += f", {info['image']}"
            if info.get("image_version"):
                runner += f" ({info['image_version']})"
            cpu = environment.get("cpu") or {}
            hardware = environment.get("hardware") or {}
            vm = (
                ", ".join(
                    filter(
                        None,
                        (
                            hardware.get("sys_vendor"),
                            hardware.get("product_name"),
                        ),
                    )
                )
                or "—"
            )
            print(
                f"| {count} | {runner} | {vm} | {cpu.get('model') or '—'} "
                f"| {cpu.get('logical_cpus') or '—'} | {environment.get('os') or '—'} "
                f"| {environment.get('gcc') or '—'} |"
            )
        print()
    baseline_rows = [
        (speedup, r) for r in results if (speedup := r.ratio) is not None
    ]
    current_rows = [
        (median, r) for r in results if (median := r.current_median) is not None
    ]
    current_rows.sort(key=lambda row: row[0], reverse=True)
    has_pypy = any(r.pypy_median is not None for r in results)
    if baseline_rows:
        baseline_rows.sort(key=lambda row: row[0])
        print(
            "### Per-problem ratio (baseline / current, smallest ratio first)"
        )
        print()
        print("| Problem | Ratio | Cases |")
        print("|---|---:|---:|")
        for speedup, result in baseline_rows:
            comparable = sum(
                1 for c in result.cases if case_ratio(c) is not None
            )
            print(f"| `{result.name}` | {speedup:.2f}x | {comparable} |")
    elif not has_pypy:
        print("### Per-problem runtime (slowest current first, seconds)")
        print()
        print("| Problem | current | Cases |")
        print("|---|---:|---:|")
        for median, result in current_rows:
            print(f"| `{result.name}` | {median:.3f} | {len(result.cases)} |")
    if has_pypy:
        print("### PyPy comparison (slowest current first, seconds)")
        print()
        print("| Problem | current | PyPy | PyPy / current | Cases |")
        print("|---|---:|---:|---:|---:|")
        for median, result in current_rows:
            pypy = result.pypy_median
            ratio = f"{pypy / median:.2f}x" if pypy is not None else "—"
            pypy_text = f"{pypy:.3f}" if pypy is not None else "—"
            print(
                f"| `{result.name}` | {median:.3f} "
                f"| {pypy_text} | {ratio} | {len(result.cases)} |"
            )
    print()
    failed = [r for r in results if r.error]
    if failed:
        print("### Problems with errors")
        print()
        print("| Problem | Error |")
        print("|---|---|")
        for result in failed[:30]:
            print(f"| `{result.name}` | {result.error} |")
    if case_errors:
        print("### Cases with errors")
        print()
        print("| Problem | Case | Error |")
        print("|---|---|---|")
        for problem, case in case_errors[:30]:
            print(f"| `{problem}` | `{case['name']}` | {case['error']} |")
    if pypy_errors:
        print("### Cases that failed under PyPy")
        print()
        print("| Problem | Case | Error |")
        print("|---|---|---|")
        for problem, case in pypy_errors[:30]:
            print(f"| `{problem}` | `{case['name']}` | {case['pypy_error']} |")
    return 0 if not failed else 1


def write_summary(
    path: Path, results: list[ProblemResult], errors: list[str]
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        environment = collect_environment()
    except Exception:
        environment = {}
    path.write_text(
        json.dumps(
            {
                "environment": environment,
                "results": [
                    {
                        "name": r.name,
                        "cases": r.cases,
                        "error": r.error,
                    }
                    for r in results
                ],
                "errors": errors,
            },
            ensure_ascii=False,
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark the generated C++ for Library Checker on selected cases"
    )
    parser.add_argument(
        "problems",
        nargs="*",
        help="problems to benchmark (default: all in the case table)",
    )
    parser.add_argument(
        "--cases",
        type=Path,
        default=DEFAULT_CASES,
        help=f"per-problem case table (default: {DEFAULT_CASES.name})",
    )
    parser.add_argument(
        "--baseline-root",
        type=Path,
        help="root of the baseline transpiler to compare with (default: current only)",
    )
    parser.add_argument(
        "--lc-root",
        type=Path,
        help="root of library-checker-problems (required unless --summarize)",
    )
    parser.add_argument("--build-dir", type=Path, default=DEFAULT_BUILD)
    parser.add_argument("--pairs", type=int, default=3)
    parser.add_argument(
        "--timeout",
        type=float,
        default=0.0,
        help="timeout per run in seconds (0 uses 1.5x the problem time limit)",
    )
    parser.add_argument(
        "--gen-timeout",
        type=float,
        default=120.0,
        help="generator timeout in seconds",
    )
    parser.add_argument(
        "--build-timeout",
        type=float,
        default=300.0,
        help="transpile and build timeout in seconds",
    )
    parser.add_argument(
        "--pypy",
        action="store_true",
        help="also measure the same cases under PyPy",
    )
    parser.add_argument(
        "--pypy-cmd", default="pypy3", help="PyPy command (default: pypy3)"
    )
    parser.add_argument(
        "--summary", type=Path, help="path to write the result JSON to"
    )
    parser.add_argument(
        "--summarize",
        type=Path,
        help="directory of summary-*.json files to aggregate",
    )
    args = parser.parse_args()

    if args.summarize is not None:
        return summarize(args.summarize)
    if args.lc_root is None:
        parser.error("--lc-root is required")
    if args.pairs <= 0:
        parser.error("--pairs must be positive")
    if args.baseline_root is not None and not args.baseline_root.is_dir():
        parser.error(f"--baseline-root does not exist: {args.baseline_root}")
    if not args.lc_root.is_dir():
        parser.error(f"--lc-root does not exist: {args.lc_root}")
    if args.pypy and shutil.which(args.pypy_cmd) is None:
        parser.error(f"PyPy not found: {args.pypy_cmd}")

    raise_stack_limit()
    try:
        cases = load_cases(args.cases)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    problems = list(dict.fromkeys(args.problems)) or sorted(cases)
    unknown = [p for p in problems if p not in cases]
    if unknown:
        print(
            f"problems not in the case table: {' '.join(unknown)}",
            file=sys.stderr,
        )
        return 1
    missing = [p for p in problems if not (SOLUTIONS / f"{p}.py").exists()]
    if missing:
        print(
            f"problems not under solutions/: {' '.join(missing)}",
            file=sys.stderr,
        )
        return 1

    args.build_dir.mkdir(parents=True, exist_ok=True)
    results: list[ProblemResult] = []
    for problem in problems:
        print(f"[{len(results) + 1}/{len(problems)}] {problem}", flush=True)
        result = bench_problem(problem, cases[problem], args)
        if result.error:
            print(f"  error: {result.error}", flush=True)
        elif result.ratio is not None:
            print(
                f"  ratio {result.ratio:.2f}x ({len(result.cases)} cases)",
                flush=True,
            )
        elif result.current_median is not None:
            extra = ""
            if result.pypy_median is not None:
                extra = f", PyPy {result.pypy_median:.3f}s"
            print(
                f"  current {result.current_median:.3f}s{extra}"
                f" ({len(result.cases)} cases)",
                flush=True,
            )
        else:
            print(f"  cannot compare ({len(result.cases)} cases)", flush=True)
        results.append(result)

    if args.summary:
        write_summary(
            args.summary,
            results,
            [f"{r.name}: {r.error}" for r in results if r.error],
        )
    ratios = [
        ratio
        for r in results
        for case in r.cases
        if (ratio := case_ratio(case)) is not None
    ]
    overall = geometric_mean(ratios)
    if overall is not None:
        print(f"overall ratio: {overall:.2f}x")
    elif any(r.current_median is not None for r in results):
        print("no baseline comparison (current only)")
    else:
        print("no comparable cases")
    return 0 if all(not r.error for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
