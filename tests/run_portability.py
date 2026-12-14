"""Compile standalone submissions and compare their output with CPython."""

import argparse
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from competitive_transpiler.compiler import compile_source
from competitive_transpiler.runtime_lib import modules


FEATURES = Path(__file__).parent / "features"
CF = ["-Wall", "-Wextra", "-Wconversion", "-static", "-DONLINE_JUDGE", "-Wl,--stack=268435456"]
PROFILES = {
    "cf20": (CF + ["-O2", "-std=c++20"], []),
    "cf23": (CF + ["-O2", "-std=c++23"], ["-lstdc++exp"]),
    "local": (["-O2", "-std=c++17"], []),
}
# Each case exercises a different part of the runtime. Keep both output formats.
CASES = [
    ("arith/basic", "wrap", False),
    ("collections/deque_bfs", "wrap", True),
    ("functions/nested_recursion", "check", False),
    ("generators/yield_from", "check", True),
    ("re/basic", "wrap", False),
    ("bigint/bigint_large", "promote", True),
    ("arith/int_limits", "check", True),
    ("io/open_fd", "wrap", False),
    ("io/fastio_boilerplate", "wrap", True),
    ("os/fd_stdin", "promote", False),
    ("os/portable_descriptors", "wrap", False),
]


def build_command(profile):
    flags, libs = PROFILES[profile]
    return ["g++", *flags, "solution.cpp", *libs, "-o", "solution.exe"]


def check_toolchain(profile):
    # Distinguish a broken toolchain from a failure in the generated runtime.
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp, "solution.cpp")
        src.write_text('#include <iostream>\nint main() { std::cout << "ok"; }\n', encoding="ascii")
        subprocess.run(build_command(profile), cwd=tmp, check=True, timeout=90)
        if subprocess.check_output([str(src.with_suffix(".exe"))], timeout=10) != b"ok":
            raise RuntimeError("Compiler smoke test failed")
        print("Toolchain OK", flush=True)


def check_headers(profile):
    # Include from the repository root: adding runtime/ to the system search
    # path would shadow the MinGW CRT's <io.h> with the runtime's own io.h.
    source = "".join(
        f'#include "competitive_transpiler/runtime/{module.name}.h"\n'
        for module in modules() if module.name not in {"bigint", "int_promote"}
    )
    flags, _ = PROFILES[profile]
    ok = True
    for mode, defines in [("wrap", []), ("promote", ["-DCOMPETITIVE_TRANSPILER_INT_PROMOTE"])]:
        log = Path("build/portability", profile, f"headers-{mode}.log")
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("wb") as output:
            result = subprocess.run(
                ["g++", *flags, *defines, "-fsyntax-only", "-x", "c++", "-"],
                input=source.encode(), stderr=output, timeout=180,
            )
        if result.returncode:
            ok = False
            print(f"FAIL headers ({mode})")
            for line in log.read_text(errors="replace").splitlines():
                if "error:" in line:
                    print(line)
        else:
            print(f"PASS headers ({mode})")
    return ok


def run_case(profile, case, mode, compact):
    src = (FEATURES / case).with_suffix(".py")
    directory = Path("build/portability", profile, case).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    cpp = directory / "solution.cpp"
    exe = directory / "solution.exe"
    with (directory / "run.log").open("w", encoding="utf-8") as log:
        def run(args, data=b"", timeout=60):
            print(*args, file=log, flush=True)
            return subprocess.run(args, cwd=directory, input=data, stdout=subprocess.PIPE,
                                  stderr=log, timeout=timeout, check=True).stdout

        try:
            data = src.with_suffix(".in")
            stdin = data.read_bytes().replace(b"\r\n", b"\n") if data.exists() else b""
            if profile.startswith("cf"):
                stdin = stdin.replace(b"\n", b"\r\n")
            expected = run([sys.executable, str(src.resolve())], stdin)
            code = compile_source(src.read_text(encoding="utf-8"), filename=src.name,
                                  int_overflow=mode, compact=compact)
            cpp.write_text(code, encoding="utf-8", newline="\n")
            run(build_command(profile), timeout=180)
            actual = run([str(exe)], stdin)
            if actual.replace(b"\r\n", b"\n") != expected.replace(b"\r\n", b"\n"):
                (directory / "expected.txt").write_bytes(expected)
                (directory / "actual.txt").write_bytes(actual)
                raise ValueError("Output differs from CPython")
        except Exception as error:
            traceback.print_exc(file=log)
            print(f"FAIL {case}: {error}", flush=True)
            log.flush()
            diagnostics = (directory / "run.log").read_text(encoding="utf-8", errors="replace")
            print("\n".join(line for line in diagnostics.splitlines() if "error:" in line)[:1200])
            return False
    print(f"PASS {case}", flush=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    args = parser.parse_args()
    check_toolchain(args.profile)
    headers_ok = check_headers(args.profile)
    passed = sum(run_case(args.profile, *case) for case in CASES)
    print(f"{args.profile}: {passed}/{len(CASES)} passed")
    return int(not headers_ok or passed != len(CASES))


if __name__ == "__main__":
    sys.exit(main())
