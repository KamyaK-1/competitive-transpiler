# Importing an unsupported name from a supported module without using it
# does not change behavior even if it is removed
from collections import ChainMap, OrderedDict, defaultdict
from itertools import tee, accumulate

d = defaultdict(int)
d["a"] += 2
print(dict(d), list(accumulate([1, 2, 3])))
