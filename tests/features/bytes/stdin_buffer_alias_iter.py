import sys

stdin = sys.stdin.buffer
input = stdin.readline
print(input())
print([line.decode().rstrip() for line in stdin])
print(list(stdin))
