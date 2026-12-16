"""cmath: complex elementary functions and constants. C++ implementation: runtime/cmath.h.

Every function taking a complex number also accepts an int, bool, or float
argument, which is converted to a complex number with a zero imaginary part.
"""

from __future__ import annotations

from ..types import BOOL, COMPLEX, FLOAT, INT, TTuple
from .registry import LIBS, NUM_KIND, Kind, P

LIBS.module("cmath", runtime=("cmath",))
LIBS.register_type(COMPLEX, numeric=True, unionable=True)


def _complex_emit(gen, e, code, t) -> str:
    if t in (INT, BOOL):
        return f"rt::ToComplex({gen.as_int(code, t)})"
    return f"rt::ToComplex({code})"


COMPLEX_KIND = Kind(
    "complex or real number",
    lambda t: t in (INT, BOOL, FLOAT, COMPLEX),
    _complex_emit,
)

Z = [P("z", COMPLEX_KIND)]

for name, cpp in (
    ("exp", "rt::CmathExp({z})"),
    ("sin", "rt::CmathSin({z})"),
    ("cos", "rt::CmathCos({z})"),
    ("tan", "rt::CmathTan({z})"),
    ("sinh", "rt::CmathSinh({z})"),
    ("cosh", "rt::CmathCosh({z})"),
    ("tanh", "rt::CmathTanh({z})"),
    ("asin", "rt::CmathAsin({z})"),
    ("acos", "rt::CmathAcos({z})"),
    ("atan", "rt::CmathAtan({z})"),
    ("asinh", "std::asinh({z})"),
    ("acosh", "rt::CmathAcosh({z})"),
    ("atanh", "rt::CmathAtanh({z})"),
    ("sqrt", "std::sqrt({z})"),
    ("log10", "rt::CmathLog10({z})"),
):
    LIBS.func(f"cmath.{name}", Z, COMPLEX, cpp)

LIBS.func(
    "cmath.log",
    [P("z", COMPLEX_KIND), P("base", COMPLEX_KIND, "")],
    COMPLEX,
    "",
    build=lambda v: (
        "rt::CmathLog(" + ", ".join(a for a in (v["z"], v["base"]) if a) + ")"
    ),
)

LIBS.func("cmath.phase", Z, FLOAT, "std::arg({z})")
LIBS.func("cmath.polar", Z, TTuple((FLOAT, FLOAT)), "rt::CmathPolar({z})")
LIBS.func(
    "cmath.rect",
    [P("r", NUM_KIND), P("phi", NUM_KIND)],
    COMPLEX,
    "rt::CmathRect({r}, {phi})",
)

for name, cpp in (
    ("isfinite", "rt::CmathIsFinite({z})"),
    ("isinf", "rt::CmathIsInf({z})"),
    ("isnan", "rt::CmathIsNan({z})"),
):
    LIBS.func(f"cmath.{name}", Z, BOOL, cpp)

LIBS.func(
    "cmath.isclose",
    [
        P("a", COMPLEX_KIND),
        P("b", COMPLEX_KIND),
        P("rel_tol", NUM_KIND, "1e-09", kwonly=True),
        P("abs_tol", NUM_KIND, "0.0", kwonly=True),
    ],
    BOOL,
    "rt::CmathIsClose({a}, {b}, static_cast<double>({rel_tol}), "
    "static_cast<double>({abs_tol}))",
)

LIBS.const("cmath.pi", FLOAT, "3.14159265358979323846")
LIBS.const("cmath.e", FLOAT, "2.71828182845904523536")
LIBS.const("cmath.tau", FLOAT, "6.28318530717958647692")
LIBS.const("cmath.inf", FLOAT, "std::numeric_limits<double>::infinity()")
LIBS.const("cmath.nan", FLOAT, "std::numeric_limits<double>::quiet_NaN()")
LIBS.const(
    "cmath.infj",
    COMPLEX,
    "rt::Complex(0.0, std::numeric_limits<double>::infinity())",
)
LIBS.const(
    "cmath.nanj",
    COMPLEX,
    "rt::Complex(0.0, std::numeric_limits<double>::quiet_NaN())",
)
