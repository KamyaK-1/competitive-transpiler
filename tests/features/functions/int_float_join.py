# Conversion warning: int and float are mixed
# Calling the same function with int and float unifies the argument
# type to float (display of int calls may differ from Python).
def half(x):
    return x / 2


print(half(4), half(5.5))
