# Expected failure: conversion error
# Accumulating an empty list (the element type cannot be determined)
from itertools import accumulate

print(list(accumulate([])), list(accumulate([], initial=5)))
