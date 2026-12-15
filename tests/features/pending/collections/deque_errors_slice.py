# Expected failure: conversion error
# Current transpiler error: deque cannot be sliced
from collections import deque

q = deque([1, 2, 3])
print(q[1:])
