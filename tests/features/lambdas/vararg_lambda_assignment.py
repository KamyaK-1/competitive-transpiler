# Assigning a lambda with variadic arguments, a default value, and
# keyword-only arguments (equivalent to def)
P = lambda *p: print(*p, sep="|")
Q = lambda a, b=2, *rest, k=5: (a, b, rest, k)


def f():
    R = lambda x, *ys: x + len(ys)
    return R(10, 1, 2)


P(1, 2, 3)
print(Q(1), Q(1, 3, 4, 5, k=9))
print(f())
