# Expected failure: conversion error
# Using max(key=) with an empty list literal (a runtime error; the
# type cannot be determined)
print(max([1], key=lambda x: x))
print(max([], key=lambda x: x))
