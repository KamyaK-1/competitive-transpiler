# == and != between None (including values returned by functions
# returning None) and values of other types
def f():
    print("f")


def g():
    return []


x = f()
y = g()
print(x != y, x == y, x == x, x != 3, y == None, 3 == x, "a" != x)
