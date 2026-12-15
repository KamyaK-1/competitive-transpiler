"""competitive_transpiler: transpiles a statically typable subset of Python to a single C++17 file."""

from .compiler import compile_file, compile_source
from .errors import CompileError

__all__ = ["CompileError", "compile_source", "compile_file"]
