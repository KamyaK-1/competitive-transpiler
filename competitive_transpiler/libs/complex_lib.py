"""Operations on the built-in complex type."""

from ..types import BOOL, COMPLEX, FLOAT, INT
from .registry import LIBS

LIBS.module("builtins", runtime=())
LIBS.register_type(COMPLEX, numeric=True, unionable=True)
LIBS.formattable(COMPLEX)
LIBS.attr(COMPLEX, "real", FLOAT, "({self}).real()")
LIBS.attr(COMPLEX, "imag", FLOAT, "({self}).imag()")
LIBS.method(COMPLEX, "conjugate", [], COMPLEX, "std::conj({self})")
LIBS.unary("-", COMPLEX, COMPLEX, "(-{x})")
LIBS.unary("+", COMPLEX, COMPLEX, "(+{x})")
LIBS.unary("abs", COMPLEX, FLOAT, "rt::ComplexAbs({x})")

for scalar in (BOOL, INT, FLOAT):
    result = FLOAT if scalar == FLOAT else INT
    real = "({self})" if scalar != BOOL else "rt::Int({self})"
    zero = "0.0" if scalar == FLOAT else "rt::Int(0)"
    LIBS.attr(scalar, "real", result, real)
    LIBS.attr(scalar, "imag", result, f"(static_cast<void>({{self}}), {zero})")
    LIBS.method(scalar, "conjugate", [], result, real)

for op, name in (
    ("+", "Add"),
    ("-", "Sub"),
    ("*", "Mul"),
    ("/", "Div"),
    ("**", "Pow"),
):
    for lhs, rhs in (
        (COMPLEX, COMPLEX),
        (COMPLEX, "int"),
        ("int", COMPLEX),
        (COMPLEX, FLOAT),
        (FLOAT, COMPLEX),
    ):
        LIBS.binop(lhs, op, rhs, COMPLEX, f"rt::Complex{name}({{l}}, {{r}})")
