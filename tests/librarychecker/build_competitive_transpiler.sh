#!/usr/bin/env bash
# competitive-verifier compile step: transpile a Python solution to C++
# with competitive_transpiler, then build it with g++.
# Usage:
#   build_competitive_transpiler.sh <solution .py> <temporary output dir>
set -eu
root="$(cd "$(dirname "$0")/../.." && pwd)"
transpiler_root="${LC_TRANSPILER_ROOT:-$root}"
src=$1
out=$2
mkdir -p "$out"
# If the first 10 lines of the solution contain
# "# transpile option: --int-overflow=promote", use that value.
opt="$(sed -n '1,10p' "$root/$src" 2>/dev/null | grep -oE -- '--int-overflow=(check|wrap|promote)' | head -1 || true)"
[ -n "$opt" ] || opt="$(sed -n '1,10p' "$src" 2>/dev/null | grep -oE -- '--int-overflow=(check|wrap|promote)' | head -1 || true)"
args=("${opt:---int-overflow=wrap}" --bounds-check=off)
# With LC_COMPACT=true (workflow input), run every transpile with --compact.
if [ "${LC_COMPACT:-}" = "true" ]; then args+=(--compact); fi
(cd "$transpiler_root" && uv run python -m competitive_transpiler "$src" -o "$out/a.cpp" "${args[@]}")
g++ -std=c++17 -O2 -w "$out/a.cpp" -o "$out/a.out"
