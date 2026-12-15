# Expected failure: build failure
# A function with paths returning a list of None and a list of int (the
# int list is not converted to the return type list[Optional[int]]).
def f(flag, n):
    if flag:
        return [None] * n
    return list(map(int, "1 2 3".split()))


a = f(False, 3)
b = f(True, 2)
print(a, b)
