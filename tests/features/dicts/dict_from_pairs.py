# dict(pairs): building a dict from a list of tuples, zip, and items();
# later keys overwrite earlier ones
pairs = [("b", 2), ("a", 1), ("b", 3)]
print(dict(pairs))
print(dict(sorted(pairs)))
print(dict(zip("xyz", [1, 2, 3])))
src = {"k": 1, "j": 2}
print(dict(src.items()), dict(src) == src, dict(src) is src)
print(dict([(1, "one"), (2, "two")])[2], len(dict(zip(range(5), range(5)))))
print(dict(enumerate("ab")), dict((c, ord(c)) for c in "ab"))
