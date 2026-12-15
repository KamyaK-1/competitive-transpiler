# Expected failure: conversion error
# Current transpiler error: function f has no argument z
def f(a, b):
    return a + b
print(f(1, z=2))
