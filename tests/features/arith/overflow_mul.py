# Transpiler option: --int-overflow=promote
# Integers exceeding 64 bits. With promote, results match
# CPython.
x = 10 ** 10
print(x * x)
