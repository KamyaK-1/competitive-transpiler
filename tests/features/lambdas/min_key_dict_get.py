# Pass the dict method d.get as the key function
d = {"a": 2, "b": 7, "c": 5}
print(max(d, key=d.get), min(d, key=d.get), sorted(d, key=d.get))
