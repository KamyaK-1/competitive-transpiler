# Expected failure: conversion error
# Current transpiler error: a defaultdict argument must be int, float,
# str, bool, list, set, dict, or a lambda taking no arguments
from collections import defaultdict

d = defaultdict(5)
