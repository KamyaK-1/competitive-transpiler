# Tuple unpacking into a list element whose type differs
# (a value of another type is later assigned to the same element).
n = 3
tags = [None] * n
vals = [None] * n
for i in range(n):
    tags[i], vals[i] = ("+-*"[i], str(i * 10))
    vals[i] = int(vals[i])
print(tags, vals)
total = 0
for i in range(n):
    if tags[i] == "+":
        total += vals[i]
    elif tags[i] == "-":
        total -= vals[i]
    else:
        total += vals[i] * 2
print(total)
