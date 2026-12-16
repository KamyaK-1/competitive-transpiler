# Complex values as dict keys and set elements.
d = {1 + 2j: "a", 3 - 4j: "b", complex(1, 2): "c"}
print(len(d), d[1 + 2j], d[complex(1, 2)], d[3 - 4j])
print(1 + 2j in d, 1 - 2j in d, 2 + 1j in d)
d[1 + 2j] = "z"
print(len(d), d[1 + 2j], list(d.items()))
print(d.get(2 + 2j), d.get(complex(3, 4)))
d.pop(3 - 4j)
print(len(d), 3 - 4j in d, list(d.items()))
del d[complex(1, 2)]
print(len(d), d)

s = {1 + 2j, 3 - 4j, complex(1, 2), 2j}
print(len(s), 1 + 2j in s, complex(3, -4) in s, 1 - 2j in s, 2j in s)
s.add(1 + 2j)
s.add(complex(0, 2))
print(len(s))
s.discard(3 - 4j)
print(len(s), 3 - 4j in s)
print(sorted(s, key=repr))

t = {(1 + 2j, 3): "tuple", (2j, 1 + 0j): "other"}
print(t[(1 + 2j, 3)], t[(complex(1, 2), 3)], (1 + 2j, 3) in t, (3, 1 + 2j) in t)
print(len({(1 + 2j, 3), (complex(1, 2), 3), (1 + 2j, 4)}))
