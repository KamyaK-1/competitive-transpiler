# Deque comparison (==, !=): empty deque([]), deque of lists, and a deque
# whose element type is determined later
from collections import deque
a = deque([1, 2, 3])
b = deque([1, 2, 3])
c = deque([])
print(a == b, a != b, a != c, c == deque([]), c != deque([]))
q = deque([[1, 2], [3, 4]])
print(q != deque([]), q == deque([[1, 2], [3, 4]]), q != deque([[1, 2]]))
e = deque([])
e.append("x")
print(e != deque([]), e == deque(["x"]))
