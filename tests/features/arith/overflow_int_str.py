# Transpiler option: --int-overflow=promote
# Integers exceeding 64 bits. With promote, results match
# CPython.
print(int("9223372036854775808"))
