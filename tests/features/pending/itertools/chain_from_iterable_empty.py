# Expected failure: conversion error
# Passing an empty list to chain.from_iterable (the element type
# cannot be determined)
from itertools import chain

print(list(chain.from_iterable([])) == [])
