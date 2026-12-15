# Expected failure: conversion error
x = []
y = sorted(x)
y.append("s")
print(x, y)
