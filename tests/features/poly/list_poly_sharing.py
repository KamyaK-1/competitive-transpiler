# A list that becomes a poly element is shared via aliases,
# arguments, return values, attributes, and rows (all variables
# sharing it have the same type)
a = [0] * 3
c = a
c[0] = "x"
print(a, c)
a[1] = 7
print(c)


def fill(xs):
    xs[0] = "p"


b = [0] * 3
fill(b)
print(b)


def make():
    return [0] * 3


m = make()
m[1] = "y"
print(m)


class Box:
    def __init__(self):
        self.v = [0] * 2


box = Box()
box.v[0] = "s"
print(box.v)

g = [[0] * 2 for _ in range(2)]
row = g[0]
row[1] = "z"
print(g)

s = "1 2 3".split()
s[2] = int(s[2]) + 1
print(" ".join(map(str, s)), s)
t = [1]
t.append("x")
print(t, len(t))
