# Built-in hash (equal tuples have equal hashes)
print(hash((1, 2)) == hash((1, 2)), hash("a") == hash("a"), hash(5))
