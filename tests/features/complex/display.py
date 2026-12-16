import math

values = [
    0j,
    1j,
    -1j,
    complex(0, -0.0),
    complex(-0.0, 0),
    complex(-0.0, -0.0),
    complex(-0.0, 2),
    complex(1.5, -0.0),
    1 + 2j,
    1 - 2j,
    -1 + 2j,
    -1 - 2j,
    complex(1.5, 2.5),
    complex(1e16, 1e-5),
    complex(0.0001, 123456789),
    complex(100.0, 0.25),
    complex(float("inf"), 1),
    complex(1, float("-inf")),
    complex(float("nan"), 1),
    complex(1, float("nan")),
    complex(math.copysign(float("nan"), -1.0), -2),
]
for z in values:
    print(str(z), "|", repr(z), "|", z, "|", f"{z!r}", "|", f"{z!s}")
print([1 + 2j, -1j, complex(-0.0, 3)])
print((complex(1, 0), 2j, complex(0, -0.0)))
print({3 + 4j: "ok"})
print(str(2j) + repr(complex(2, 0)) + str(complex(0, -2)))
