# Assigning a float to an element of an int list aligns the whole list to
# float (only float elements are printed)
n = 6
numerator = [n + k for k in range(3)]
denominator = [k + 1 for k in range(3)]
numerator[1] /= 2
denominator[2] /= 4
print(numerator[1], denominator[2], len(numerator), numerator[1] * 2)
xs = [1, 2, 3]
xs[0] = 0.5
print(xs[0], len(xs))
