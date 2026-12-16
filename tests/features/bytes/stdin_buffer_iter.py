import sys

print(list(sys.stdin.buffer))
print([line.strip() for line in sys.stdin.buffer])
