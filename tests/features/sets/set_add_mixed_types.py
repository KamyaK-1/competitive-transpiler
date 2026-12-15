# A set whose element types do not match: values passed to add,
# discard, and remove become the element union type (False and 0,
# True and 1 are the same element)
s = set()
s.add(0)
s.add(False)
print(s, len(s))

t = set()
t.add(True)
t.add(1)
t.add("x")
print(len(t), 1 in t, "x" in t, 2 in t)
t.discard(True)
print(t)
t.remove("x")
print(t)
