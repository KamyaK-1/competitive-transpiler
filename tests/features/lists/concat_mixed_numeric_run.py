# Concatenating lists mixing int and float runs by aligning to float (int
# elements display as float, so only float elements are printed)
NEG = float("-inf")
K = 3
a = [0] + [NEG] * K
print(len(a), a[1], a[0] < 1, a[0] + 0.5)
b = [2.5] + [1] * 2
print(len(b), b[0], b[1] + 0.25)
