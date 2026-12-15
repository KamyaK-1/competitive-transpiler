# Transpiler option: --int-overflow=promote
# Integers exceeding 64 bits. With promote, results match
# CPython.
print(sum([1 << 62, 1 << 62]))
