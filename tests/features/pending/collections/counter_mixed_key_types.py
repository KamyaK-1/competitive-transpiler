# Expected failure: conversion error
# A Counter whose key type is both int and str (the transpiler fixes
# the key type to one type)
from collections import Counter

d = Counter([3, 1, 3])
d["new"] = 4
print(d[3], d["new"], len(d))
