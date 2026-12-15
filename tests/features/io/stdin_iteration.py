# Iterating sys.stdin reads the remaining lines (excluding those already
# read by input and readline)
import sys
from sys import stdin

first = input()
second = stdin.readline().strip()
for i, line in enumerate(sys.stdin):
    print(i, line.strip())
print(first, second)
print(list(sys.stdin))
