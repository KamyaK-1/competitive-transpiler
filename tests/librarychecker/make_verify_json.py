"""Build competitive-verifier's verify_files.json from solutions/*.py.

Read the problem URL from the `# competitive-verifier: PROBLEM <URL>`
near the top of each solution. Compilation (transpile and g++) runs
once per solution; the built executable is called once per test case.
Artifacts are placed outside the repository (build/lc/).

Usage (in this directory):
  uv run python make_verify_json.py [solution name...]
"""

from __future__ import annotations

import json
import os
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WORK = ROOT / "build" / "lc"
VERIFIER_CONFIG = ROOT / ".cache" / "lc" / "competitive-verifier"
CACHE = VERIFIER_CONFIG / "cache" / "library-checker-problems"
# This machine is slower than the Library Checker judge, so double
# the time limit. If neither info.toml nor timelimits.json has one,
# use 10 seconds.
TLE_FACTOR = float(
    os.environ.get("LC_TLE_FACTOR", "2")
)  # Override with the LC_TLE_FACTOR environment variable.
DEFAULT_TLE = float(os.environ.get("LC_DEFAULT_TLE", "10"))
ATTR = re.compile(r"#\s*competitive-verifier:\s*PROBLEM\s+(\S+)")


def time_limit(problem_url: str) -> float:
    """Return the scaled time limit in seconds, falling back to DEFAULT_TLE."""
    name = problem_url.rstrip("/").rsplit("/", 1)[-1]
    for info in CACHE.glob(f"*/{name}/info.toml"):
        limit = tomllib.loads(info.read_text(encoding="utf-8")).get("timelimit")
        if limit is not None:
            return limit * TLE_FACTOR
    # GitHub Actions has no cache before verification starts. Use the
    # equivalent timelimits.json (problem name -> timelimit) instead.
    limits = json.loads((HERE / "timelimits.json").read_text(encoding="utf-8"))
    if name in limits:
        return limits[name] * TLE_FACTOR
    return DEFAULT_TLE


def main(names: list[str]) -> int:
    files: dict[str, dict] = {}
    for src in sorted((HERE / "solutions").glob("*.py")):
        if names and src.stem not in names:
            continue
        m = ATTR.search(
            "\n".join(src.read_text(encoding="utf-8").splitlines()[:5])
        )
        if not m:
            print(f"no PROBLEM line: {src.name}", file=sys.stderr)
            continue
        build = WORK / "build" / src.stem
        rel = src.relative_to(HERE).as_posix()
        tle = time_limit(m.group(1))
        # Do not wrap the executable in `timeout`: timeout creates a
        # separate process group, so competitive-verifier's forced
        # termination on TLE would not reach the executable.
        verification = {
            "type": "problem",
            "name": src.stem,
            "problem": m.group(1),
            "compile": [
                "bash",
                str(HERE / "build_competitive_transpiler.sh"),
                str(src),
                str(build),
            ],
            "command": [str(build / "a.out")],
            "tle": tle,
        }
        if os.environ.get("LC_PYPY") == "1":
            del verification["compile"]
            verification["command"] = [
                "env",
                "PYTHONINTMAXSTRDIGITS=0",
                "pypy3",
                str(src),
            ]
        files[rel] = {"verification": [verification]}
    WORK.mkdir(parents=True, exist_ok=True)
    out = WORK / "verify_files.json"
    out.write_text(
        json.dumps({"files": files}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"{len(files)} files: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
