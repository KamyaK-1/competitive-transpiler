# Expected failure: conversion error
a = []
b = a[:]
b.append("s")
print(a, b)
