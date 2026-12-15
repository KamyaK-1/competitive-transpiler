# The operand of x is None / x is not None is evaluated even when the
# result is determined by the type (side effects remain)
def counter():
    print("called")
    return 3


print(counter() is None)
print(counter() is not None)
print((y := counter()) is None, y)
