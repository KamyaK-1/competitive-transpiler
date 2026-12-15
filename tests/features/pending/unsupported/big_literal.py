# Expected failure: conversion error
# Current transpiler error: integer literal exceeding 64 bits
print(10 ** 20 + 123456789012345678901234567890)
