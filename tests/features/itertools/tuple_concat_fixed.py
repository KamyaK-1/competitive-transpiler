# Concatenating a variable-length tuple and a fixed-length tuple
a = tuple([1, 2, 3])
print(a + (4,), (0,) + a)
