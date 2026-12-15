# Transpilation warning: the element type of an empty container
# cannot be determined, so int is assumed
# An empty container whose elements are never observed gives the same
# result regardless of element type, so int is assumed.
x = []
print(len(x), x, bool(x), x == [])
