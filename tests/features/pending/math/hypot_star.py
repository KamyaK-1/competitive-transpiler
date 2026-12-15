# Expected failure: conversion error
# Current transpiler error: starred arguments to math.hypot are
# not supported
import math

xs = [3, 4]
print(math.hypot(*xs))
