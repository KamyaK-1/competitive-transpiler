# Even if a condition value's type is fixed after analyzing another
# function, only the taken branch is reflected in the type.


def make_int():
    return 3


def make_str():
    return "a"


x = make_int()
if x is None:
    y = [1]
else:
    y = 2
print(y)

s = make_str()
if s is None:
    z = [1]
else:
    z = "b"
print(z)

if isinstance(x, int):
    w = x + 1
else:
    w = "no"
print(w)

v = [1] if x is None else 5
print(v)
