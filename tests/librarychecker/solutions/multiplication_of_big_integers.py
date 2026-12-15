# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/multiplication_of_big_integers
# Transpiler option: --int-overflow=promote
import sys

input = sys.stdin.readline

t = int(input())
out = []
for _ in range(t):
    a, b = input().split()
    out.append(int(a) * int(b))
print("\n".join(map(str, out)))
