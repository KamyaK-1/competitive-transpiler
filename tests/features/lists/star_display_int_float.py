# Lists mixing int and float (including starred unpacking) keep each
# element's type individually
a = [1, 2, 3]
c = [1.5, *a]
print(c)
