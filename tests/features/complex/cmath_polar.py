# cmath polar/rect conversion, closeness, classification, and constants.
import cmath


def show_polar(z):
    r, phi = cmath.polar(z)
    print(round(r, 10) + 0.0, round(phi, 10) + 0.0)


print(cmath.pi, cmath.e, cmath.tau)
print(cmath.inf, cmath.nan, cmath.isinf(cmath.inf), cmath.isnan(cmath.nan))
print(cmath.infj, cmath.nanj)
show_polar(3 + 4j)
show_polar(0)
show_polar(1)
show_polar(complex(0, -2))
show_polar(-5)
print(cmath.rect(2, 0), cmath.rect(0, 1.5))
z = cmath.rect(2, 0.5)
print(round(z.real, 10) + 0.0, round(z.imag, 10) + 0.0)
z = cmath.rect(3, cmath.pi)
print(round(z.real, 10) + 0.0, round(z.imag, 10) + 0.0)
print(cmath.rect(-1, 0))
print(cmath.isclose(1 + 1j, 1 + 1j), cmath.isclose(1, 2))
print(cmath.isclose(complex(1, 1), complex(1.000000001, 1)))
print(cmath.isclose(100, 101, rel_tol=0.0100001), cmath.isclose(100, 101))
print(cmath.isclose(0j, 1e-10, abs_tol=1e-9))
print(cmath.isclose(cmath.inf, cmath.inf), cmath.isclose(cmath.nan, cmath.nan))
print(cmath.isfinite(1), cmath.isfinite(True), cmath.isfinite(cmath.infj))
print(cmath.isinf(1), cmath.isinf(complex(0, cmath.inf)), cmath.isinf(2.5))
print(cmath.isnan(1j), cmath.isnan(cmath.nanj), cmath.isnan(0.0))
