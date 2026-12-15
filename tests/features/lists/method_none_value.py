# Using the value of built-in methods that return None (append, add, sort,
# update, etc.)
s = {1, 2}
print(s.add(5))
print(sorted(s))
l = [3]
print(l.append(4), l.sort(), l.reverse())
d = {}
print(d.update({1: 2}), d.clear())
