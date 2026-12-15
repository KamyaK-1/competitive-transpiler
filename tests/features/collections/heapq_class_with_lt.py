# Expected failure: output mismatch
# Putting objects of a class defining __lt__ into heapq (the transpiler
# ignores __lt__ and pops them in insertion order)
import heapq


class Item:
    def __init__(self, key, name):
        self.key = key
        self.name = name

    def __lt__(self, other):
        return self.key < other.key


heap = []
for key, name in [(5, "e"), (1, "a"), (3, "c"), (4, "d"), (2, "b")]:
    heapq.heappush(heap, Item(key, name))
while heap:
    item = heapq.heappop(heap)
    print(item.key, item.name)
