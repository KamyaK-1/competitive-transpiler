# Expected failure: conversion error
# Current transpiler error: argument b of function f is not passed
def f(a, b, c=0):
    return a + b + c
print(f(1, c=2))
