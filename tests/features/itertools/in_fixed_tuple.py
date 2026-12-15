# Comparing a variable-length tuple (a permutations result) with a
# fixed-length tuple
from itertools import permutations

perms = list(permutations([1, 2, 3], 2))
print((1, 2) in perms, perms[0] == (1, 2), (3, 3) in perms)
