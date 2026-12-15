# Conversion warning: int and float are mixed
NEG = float("-inf")
a = [0] + [NEG] * 3
print(len(a), a[0] < 1, a[1])
b = [1] + [2.5]
print(len(b), b[1])
