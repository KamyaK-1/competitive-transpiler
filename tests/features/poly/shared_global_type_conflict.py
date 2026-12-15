# A module variable referenced from a function stays a single
# variable (value flow across functions is not tracked)
x = 1


def f():
    return x


print(f())
x = "a"
print(f())
