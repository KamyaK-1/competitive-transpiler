# Expected failure: conversion error
# Current transpiler error: print's file supports only sys.stdout
# or sys.stderr
import sys
print("x", file=sys.stdin)
