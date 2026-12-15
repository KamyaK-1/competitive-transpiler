from collections import Counter

d = {2: "a", 3: "b"}
print(2.5 in d, 2.0 in d, -2.5 in d)
print(d.get(2.5, "x"), d.get(2.0, "x"), d.setdefault(2, "z"))
s = {2, 3}
print(2.5 in s, 2.0 in s)
f = frozenset({2, 3})
print(2.5 in f, 2.0 in f)
try:
    del d[2.5]
except KeyError as e:
    print("KeyError", e.args[0])
try:
    d.pop(2.5)
except KeyError as e:
    print("KeyError", e.args[0])
print(d.pop(2.0), d.pop(2.5, "x"))
s.discard(2.5)
try:
    s.remove(2.5)
except KeyError as e:
    print("KeyError", e.args[0])
print(sorted(d.items()), sorted(s))
c = Counter([2, 3])
del c[2.5]
print(sorted(c.items()))
