import sys


def ints():
    for line in sys.stdin.buffer:
        yield from map(int, line.split())


it = ints()
print("first", next(it))
print("second", next(it))
print("rest", list(it))
