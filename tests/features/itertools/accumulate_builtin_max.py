# Pass the built-in function max to accumulate
from itertools import accumulate

print(list(accumulate([3, 1, 4, 1, 5], max)), list(accumulate([3, 1, 4, 1, 5], min)))
