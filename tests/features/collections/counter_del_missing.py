from collections import Counter

c = Counter([1, 2, 2, 3])
del c[99]
del c[2]
del c[99]
print(sorted(c.items()), len(c), c[99])

d = Counter("abca")
del d["z"]
del d["a"]
print(sorted(d.items()))
