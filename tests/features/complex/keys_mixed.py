# Mixed numeric keys: 1, 1.0, True and 1+0j are the same key (likewise for 0).
d = {1: "int", 2.0: "float", True: "bool", 1 + 0j: "complex"}
print(len(d), d[1], d[1.0], d[True], d[1 + 0j], list(d.items()))

d = {1 + 0j: "complex", 1: "int", 1.0: "float"}
print(len(d), d[1.0], d[True], list(d.keys()), type(next(iter(d))).__name__)

d = {0.0: "float", False: "bool", 0j: "complex", 0: "int"}
print(len(d), d[0], d[False], d[0j], d[0.0], list(d.keys()))

d = {-1: "int", -1.0: "float", complex(-1, 0): "complex"}
print(len(d), d[-1.0], d[-1 + 0j], list(d.keys()))

e = {2.5: "real", 3: "int"}
print(e[2.5 + 0j], e[3 + 0j])
print(2 + 0j in e, 2.5 in e, 1 + 1j in e, complex(2, 1) in e, 2.0 in e)
print(e.get(1 + 0j), e.get(2 + 0j), e.get(2.5 - 0j))
e.pop(3.0)
print(len(e), list(e.items()))
del e[complex(2.5, -0.0)]
print(len(e), e)

f = {1 + 0j: "complex"}
print(f[1], f[1.0], f[True], 1.0 in f, True in f)
g = {}
g[True] = "bool"
g[1 + 0j] = "complex"
print(len(g), g[1], list(g.keys()), type(next(iter(g))).__name__)

s = {1, 1.0, True, 1 + 0j, 2.5}
print(len(s), 1 + 0j in s, 1.0 in s, True in s, complex(2.5, 0) in s, 1 + 1j in s)
s.discard(1.0)
print(len(s), 1 in s, 1 + 0j in s)
s.add(0j)
s.add(False)
s.add(0.0)
print(len(s), 0 + 0j in s, False in s, 0 in s)
s.discard(complex(2.5, 0))
print(len(s), 2.5 in s, sorted(s, key=repr))

h = {2**60: "big"}
print(h[float(2**60)], h[complex(2**60, 0)], complex(2**60, 0) in h)
print(h.get(2**60 + 1), (2**60 + 1) + 0j in h)
