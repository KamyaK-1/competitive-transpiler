# Expected failure: conversion error
n = 5
a = []
b = a if n > 0 else []
b.append("s")
print(a, b)
