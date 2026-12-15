# Expected failure: build failure
# Appending a list later to an empty deque([]) (output assumes the element
# type is int)
from collections import deque
q = deque([])
q.append([0, 5])
q.append([1, 6])
while q:
    a, b = q.popleft()
    print(a, b)
