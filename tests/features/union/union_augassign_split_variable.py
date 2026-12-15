# The same variable name is used for a str value and an int
# value (separate flow means a separate variable). Augmented
# assignment multiplying an int value by a str.
a = '456'
a *= 3
print(a)

a = 3
a *= '789'
print(a)

b = 2
b *= 'ab'
b += 'c'
print(b)
