# Passing a union value to two-argument max and min: compare
# per arm; an arm with a mismatched type raises TypeError.
import sys
n = len(sys.argv)
v = 5 if n < 3 else "x"
print(max(3, v), min(v, 9))
try:
    w = "x" if n < 3 else 4
    print(max(3, w))
except TypeError as e:
    print(e)
try:
    print(min(w, 3))
except TypeError as e:
    print(e)
