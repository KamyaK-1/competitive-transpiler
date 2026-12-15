# Applying len, subscripts, methods, operations, iteration,
# sum, etc. to a union-typed variable holding values of different
# types: dispatch is by the runtime type.
import sys

n = len(sys.argv)
x = [1, 2, 3] if n > 3 else "abc"
print(len(x), x[1], x[-1], x[0:2])
for c in x:
    print(c, end=" ")
print()
print(sorted(x), list(x), sum([1, 2]))
y = [1, 2] if n > 3 else (4, 5, 6)
print(len(y) + 1, y[0], max(y), sum(y), [v * 2 for v in y])
z = ["a", "b"] if n > 3 else "cd"
print(z * 2, z + z if n < 3 else z)
w = {"k": 1} if n > 3 else [7, 8]
print(len(w), w == {"k": 1}, w == [7, 8])
t = [3, 1, 2] if n > 3 else [9, 8]
t.append(5)
t.sort()
print(t, t.count(5), t.index(5))
s = "x y z" if n < 3 else ["x"]
print(s.split(), s.upper(), s.replace("y", "Y"))
k = ["p", "q"] if n > 3 else "rs"
print("-".join(k), "".join(k))
