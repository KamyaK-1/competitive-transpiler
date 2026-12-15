# Expected failure: conversion error (passing str to join is not supported)
# str.join accepts str or any iterable of str elements. Passing
# str joins it one character at a time
s = "abc"
print("#".join(s))
print("".join(s))
t = "#" + "#".join(s) + "#"
print(t, len(t))
