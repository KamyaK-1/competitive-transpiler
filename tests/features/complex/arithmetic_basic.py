z = 1 + 2j
w = 3 - 4j
print(z + w, z - w, w - z, -z, +z)
print(z * w, w * z, z * z, w * w)
print((1 + 2j) / (1 + 1j), (3 + 4j) / (1 - 1j), z / 2, z / w)
print(z + 1, 1 + z, z - 1, 1 - z, z * 2, 2 * z, z * 0.5, 0.5 * z)
print(z + 1.5, 1.5 - z, z / 0.5)
print(z + True, True + z, z * True, False * z, z + False)
print(True * 2j, 3 * 1j, 1j * 3)
print(complex(), complex(3), complex(2.5), complex(True), complex(1 + 2j))
print(complex(-0.0, 0.0), complex(0, -0.0))
print(complex(1, 2), complex(1.5, -0.5), complex(True, True), complex(2, 0))
print(complex(1 + 2j, 3), complex(1, 2 + 3j))
a = z
a += 1
a -= 2j
a *= 3
a /= 2
print(a)
b = 1 + 1j
b *= b
print(b)
