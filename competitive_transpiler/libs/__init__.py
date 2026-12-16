"""Functionality modules for the standard library (the registry is registry.py). Imported modules register themselves."""

# Preserve registration order for modules with import-time side effects.
from . import memoryview_lib  # noqa: F401

# isort: split
from . import (  # noqa: F401
    array_lib,
    datetime_lib,
    decimal_lib,
    file_lib,
    io_lib,
)

# isort: split
from . import (  # noqa: F401
    cmath_lib,
    complex_lib,
    fractions_lib,
    heapq_lib,
    math_lib,
    os_lib,
    pprint_lib,
    queue_lib,
    random_lib,
    re_lib,
    slice_lib,
    string_lib,
    sys_lib,
    time_lib,
    types_lib,
)
from .registry import LIBS

__all__ = ["LIBS"]
