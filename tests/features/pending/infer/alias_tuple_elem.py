# Expected failure: conversion error
a = []
t = (a, 1)
t[0].append("x")
print(a, t)
