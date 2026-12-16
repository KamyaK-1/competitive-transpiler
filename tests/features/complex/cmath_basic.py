# cmath exponential, logarithmic, and trigonometric functions.
# Transcendental results are printed rounded to avoid depending on the
# last digit of the underlying libm functions.
import cmath


def show(z):
    print(round(z.real, 10) + 0.0, round(z.imag, 10) + 0.0)


print(cmath.exp(0), cmath.sqrt(-1), cmath.cos(0j))
show(cmath.exp(1))
show(cmath.exp(True))
show(cmath.exp(1 + 2j))
show(cmath.exp(2.5))
show(cmath.sqrt(2))
show(cmath.sqrt(-4))
show(cmath.log(10))
print(cmath.log(10, 10), cmath.log10(1000))
show(cmath.log10(2))
show(cmath.log(complex(-1, 1)))
show(cmath.log(8, 2))
show(cmath.sin(1))
show(cmath.cos(1))
show(cmath.tan(1))
show(cmath.sin(1 + 1j))
show(cmath.cos(1 + 1j))
show(cmath.tan(1 + 1j))
show(cmath.sinh(1))
show(cmath.cosh(1))
show(cmath.tanh(1))
show(cmath.sinh(1j))
show(cmath.cosh(1j))
show(cmath.tanh(0.5 + 0.25j))
print(cmath.sin(0.0), cmath.cos(0), cmath.tanh(0j))
