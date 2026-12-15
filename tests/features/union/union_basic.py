# Variables, conditional expressions, and function returns
# (unions) that can hold values of different types (list, int,
# etc.): storing, passing, displaying, truthiness, and equality
# comparisons.
import sys

n = len(sys.argv)
y = [1, 2] if n > 3 else 5
print(y, bool(y))
z = "a"
if n < 3:
    z = [1, 2]
print(z, bool(z), z == [1, 2], z == "a", z != 3)
w = (1, "x") if n > 3 else {"k": 1}
print(w)


def pick(k):
    if k:
        return [k]
    return -1


print(pick(0), pick(3), pick(0) == -1)
items = [pick(0), pick(1), pick(2)]
print(items)
