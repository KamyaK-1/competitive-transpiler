# Expected failure: conversion error
# Current transpiler error: not supported because evaluation order
# would change
def f(a, b):
    return a - b
print(f(b=int(input()), a=int(input())))
