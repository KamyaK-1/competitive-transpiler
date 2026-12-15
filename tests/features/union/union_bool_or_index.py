# Use an int-or-bool or result as a list index.
nxt = [[0] * 3 for _ in range(2)]
for smaller in range(2):
    for x in range(3):
        nxt[smaller or x < 2][x == 1] += 1
print(nxt)
