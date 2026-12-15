# Expected failure: conversion error
# Current transpiler error: lambda takes 2 arguments, but 1 value
# is passed
print(sorted([3, 1], key=lambda a, b: a))
