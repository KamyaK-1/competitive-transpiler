# Expected failure: conversion error
# A standard-library module that the transpiler does not support.
# The import succeeds under CPython, so the body runs.
try:
    import decimal
except ImportError:
    decimal = None

print(decimal is not None)
