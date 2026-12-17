def pairs(values):
    for i, pair in enumerate(zip(values, range(10**9)), 1):
        yield i, pair


def quotients(values):
    for x in values:
        yield 12 // x


items = [1, 2]
it = pairs(items)
print(next(it))
items[1] = 3
items.append(4)
print(list(it))

q = quotients([3, 0, 6])
print(next(q))
try:
    print(next(q))
except ZeroDivisionError:
    print("zero")
print(next(q, -1))
