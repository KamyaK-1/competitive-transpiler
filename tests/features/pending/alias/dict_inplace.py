# Expected failure: conversion error
# Current transpiler error: dict
d = {"a": 1}
e = d
d |= {"b": 2}
print(d, e)
