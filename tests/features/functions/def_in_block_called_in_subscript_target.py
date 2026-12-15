# Expected failure: conversion error
# Calling a function defined in an if / else block inside the subscript
# of a subscript assignment is treated as a nested function.
# (Calling the same function outside the assignment target, or defining
# it at module level, can be converted.)
n = 2
if n == 0:
    print("zero")
else:
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    parent[find(0)] = find(1)
    print(parent)
