# Expected failure: output mismatch
# Accumulation of bool (CPython leaves only the first element as True)
from itertools import accumulate

print(list(accumulate([True, False, True])))
