# cmath inverse trigonometric and hyperbolic functions, and phase.
# Results are printed rounded (see cmath_basic.py).
from cmath import acos, acosh, asin, asinh, atan, atanh, phase


def show(z):
    print(round(z.real, 10) + 0.0, round(z.imag, 10) + 0.0)


show(asin(0.5))
show(acos(0.5))
show(atan(0.5))
show(asin(2))
show(acos(2))
show(atan(1 + 1j))
show(asin(complex(0, 1)))
show(acos(complex(0, 1)))
print(atan(0), acos(1), asin(0j))
show(asinh(1))
show(acosh(2))
show(atanh(0.5))
print(acosh(1), atanh(0))
show(asinh(complex(1, 1)))
show(acosh(-1))
show(atanh(complex(0, 0.5)))
print(round(phase(1 + 1j), 10) + 0.0, round(phase(1), 10) + 0.0, round(phase(-1j), 10) + 0.0)
print(round(phase(complex(-1, -0.0)), 10) + 0.0, round(phase(0j), 10) + 0.0)
