# Lists are references: assignment and passing share the same object, while + creates a new list.
def add_one(xs):
    xs.append(1)


def rebind(xs):
    xs = xs + [2]
    return xs


a = [0]
add_one(a)
b = rebind(a)
print(a, b)
c = a
c += [5]
print(a, c)
d = a + [6]
print(a, d)
m = [[0] * 2] * 2
m[0][0] = 7
print(m)
x = [1, 2, 3]
y = x[:]
y[0] = 100
print(x, y)
rows = [[0, 0], [0, 0]]
row = rows[0]
row[1] = 9
print(rows)
