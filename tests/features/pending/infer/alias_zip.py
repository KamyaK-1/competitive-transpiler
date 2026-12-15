# Expected failure: conversion error
a = []
b = []
for x, y in zip([a], [b]):
    x.append(1.5)
    y.append("s")
print(a, b)
