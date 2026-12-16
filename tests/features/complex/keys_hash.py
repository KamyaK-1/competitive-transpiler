# Equal numbers hash equally across int, float, bool and complex.
print(hash(1) == hash(1.0) == hash(1 + 0j) == hash(True))
print(hash(0) == hash(0.0) == hash(0j) == hash(False) == hash(-0.0) == hash(complex(-0.0, -0.0)))
print(hash(-1) == hash(-1.0) == hash(-1 + 0j))
print(hash(2) == hash(2.0) == hash(2 + 0j))
print(hash(2.5) == hash(2.5 + 0j) == hash(complex(2.5, -0.0)))
print(hash(1 + 2j) == hash(complex(1, 2)))
print(hash(1 + 2j) != hash(1 - 2j), hash(1 + 2j) != hash(2 + 1j))
print(hash(2**60) == hash(float(2**60)) == hash(complex(2**60, 0)))
print(hash((1, 2)) == hash((1.0, 2.0)) == hash((1 + 0j, 2)))
print(hash((2.5, 1 + 2j)) == hash((2.5 + 0j, complex(1, 2))))
print(hash(5), hash(1 + 0j), hash(0j), hash(2.0))

from collections import Counter

c = Counter([1 + 0j, 1, 1.0, True, 2j, complex(0, 2)])
print(len(c), c[1], c[1 + 0j], c[1.0], c[2j], c[3j])
