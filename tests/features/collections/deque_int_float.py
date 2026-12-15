# A deque mixing int and float elements (each element is int or float
# individually)
from collections import deque

f = deque([1.5, 2.5])
f.append(3)
print(f)
