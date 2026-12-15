def f():
    return [1, 2, 3]


def g():
    return 4


print(*f(), g())
