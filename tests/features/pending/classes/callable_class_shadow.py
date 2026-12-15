# Expected failure: conversion error
# Overwriting a class-attribute function with an instance attribute
# makes it either the raw function or a bound method, decided at runtime


def combine(self, a, b):
    return a + b


class A:
    op = combine

    def set(self):
        self.op = combine


a = A()
a.set()
print(a.op is not None)
