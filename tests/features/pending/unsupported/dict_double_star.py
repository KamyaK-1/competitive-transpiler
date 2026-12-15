# Expected failure: conversion error
# Current transpiler error: ** unpacking is not supported
a = {1: 2}
b = {**a}
print(b)
