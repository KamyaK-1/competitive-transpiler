"""Build the browser converter site into build/site/.

The source page lives in site/ (index.html, worker.js, assets). This script
assembles a self-contained deployment directory in build/site/:

  build/site/competitive_transpiler.zip   transpiler package (Python files, runtime headers and ORDER)
                                          unpacked by the page inside Pyodide
  build/site/pyodide/                     Pyodide distribution (only with --pyodide; otherwise loaded from a CDN)
  build/site/vendor/                      editor bundle and third-party licenses (requires Node.js)

Usage:
  uv run python tools/build_site.py
  uv run python tools/build_site.py --pyodide PATH/node_modules/pyodide
Local preview: uv run python -m http.server 8000 --directory build/site
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "site"
OUTPUT = ROOT / "build" / "site"
PYODIDE_FILES = (
    "pyodide.js",
    "pyodide.asm.js",
    "pyodide.asm.wasm",
    "python_stdlib.zip",
    "pyodide-lock.json",
)
SHORT_COMMIT = re.compile(r"[0-9a-f]{7,40}")
# Entries in site/ that are build inputs or stale outputs, not page files.
NOT_PAGE = {"editor", "vendor", "pyodide", "competitive_transpiler.zip"}


def _commit() -> str:
    """Return the 7-character commit hash of this checkout, or "unknown".

    A checkout is only recognized when ROOT itself is the repository top
    level; exported trees without .git must not pick up an enclosing
    repository's HEAD.
    """
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=True,
        )
        if Path(top.stdout.strip()).resolve() != ROOT.resolve():
            return "unknown"
        result = subprocess.run(
            ["git", "rev-parse", "--short=7", "HEAD"],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    sha = result.stdout.strip()
    return sha[:7] if SHORT_COMMIT.fullmatch(sha) else "unknown"


def _write_entry(z: zipfile.ZipFile, name: str, data: bytes) -> None:
    # Fix the timestamp so the same inputs produce the same archive.
    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, data)


def build_zip(dest: Path) -> int:
    src = ROOT / "competitive_transpiler"
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        _write_entry(
            z, "competitive_transpiler/LICENSE", (ROOT / "LICENSE").read_bytes()
        )
        for p in sorted(src.rglob("*")):
            # _build_info.py is generated below; never copy a stale file from the source tree.
            if (
                p.is_file()
                and "__pycache__" not in p.parts
                and p.name != "_build_info.py"
                and p.suffix in (".py", ".h", "")
            ):
                _write_entry(z, p.relative_to(ROOT).as_posix(), p.read_bytes())
        # The browser build has no git checkout, so the commit is embedded in the archive.
        _write_entry(
            z,
            "competitive_transpiler/_build_info.py",
            f'COMMIT = "{_commit()}"\n'.encode(),
        )
    return dest.stat().st_size


def assemble_site() -> None:
    """Copy the page source files from site/ into build/site/."""
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True)
    for entry in SOURCE.iterdir():
        if entry.name in NOT_PAGE:
            continue
        dest = OUTPUT / entry.name
        if entry.is_dir():
            shutil.copytree(
                entry, dest, ignore=shutil.ignore_patterns("__pycache__")
            )
        else:
            shutil.copy2(entry, dest)


def build_editor_bundle() -> None:
    """Bundle the browser editor (CodeMirror) from site/editor/ into build/site/vendor/."""
    src = SOURCE / "editor"
    npm = shutil.which("npm")
    if npm is None:
        raise SystemExit(
            "npm が見つかりません: エディタのバンドルには Node.js が必要です"
        )
    subprocess.run(
        [npm, "ci", "--ignore-scripts", "--no-fund", "--no-audit"],
        cwd=src,
        check=True,
    )
    dest = OUTPUT / "vendor" / "codemirror.js"
    subprocess.run(["node", "build.js"], cwd=src, check=True)
    print(f"build/site/vendor/codemirror.js: {dest.stat().st_size} バイト")


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        "--pyodide",
        type=Path,
        help="Pyodide distribution directory (e.g. npm node_modules/pyodide); copied to build/site/pyodide/",
    )
    args = ap.parse_args()
    assemble_site()
    size = build_zip(OUTPUT / "competitive_transpiler.zip")
    print(f"build/site/competitive_transpiler.zip: {size} バイト")
    build_editor_bundle()
    if args.pyodide:
        dest = OUTPUT / "pyodide"
        dest.mkdir(exist_ok=True)
        for name in PYODIDE_FILES:
            shutil.copy2(args.pyodide / name, dest / name)
        print(
            f"build/site/pyodide/: {sum(f.stat().st_size for f in dest.iterdir()) // 1024} KB"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
