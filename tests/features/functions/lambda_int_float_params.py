# Calling the same function with int and float (the transpiler aligns
# arguments to float)
add = lambda a, b: a + b
print(add(1, 2), add(1.5, 2.5))
