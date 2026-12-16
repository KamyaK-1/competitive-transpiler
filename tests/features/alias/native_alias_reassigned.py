import sys

best = sys.maxsize
answer = ""
for i in range(3):
    cost = 3 - i
    if cost < best:
        answer = str(i)
        best = cost
print(best)
print(answer)
