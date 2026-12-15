# callable(x): functions, classes, and lambdas are true; numbers, strings,
# lists, and class instances (without __call__) are false
def f(x):
    return x


class A:
    pass


class B:
    def __call__(self):
        return 1


g = lambda: 0
print(callable(f), callable(A), callable(g), callable(len), callable(int))
print(callable(3), callable("s"), callable([1]), callable(A()), callable(B()), callable(None))
