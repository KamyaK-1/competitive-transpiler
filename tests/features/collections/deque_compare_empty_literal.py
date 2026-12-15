# Expected failure: build failure
# Comparing a deque of lists with an empty deque([]) (the empty literal's
# element type is assumed to be int)
from collections import deque
queue = deque([[1, 2]])
while queue != deque([]):
    x, y = queue.popleft()
    print(x, y)
