# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/subset_convolution
import sys

input = sys.stdin.readline

MOD = 998244353

n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
size = 1 << n

pc = [0] * size
for s in range(1, size):
    pc[s] = pc[s >> 1] + (s & 1)

# Zeta transform over subsets grouped by degree (the number of set bits)
fa = [[0] * size for _ in range(n + 1)]
fb = [[0] * size for _ in range(n + 1)]
for s in range(size):
    fa[pc[s]][s] = a[s]
    fb[pc[s]][s] = b[s]
for k in range(n + 1):
    ra = fa[k]
    rb = fb[k]
    for i in range(n):
        bit = 1 << i
        for s in range(size):
            if s & bit:
                ra[s] = (ra[s] + ra[s ^ bit]) % MOD
                rb[s] = (rb[s] + rb[s ^ bit]) % MOD
# Convolution by degree. h[k][s] = sum_{i + j = k} fa[i][s] * fb[j][s]
h = [[0] * size for _ in range(n + 1)]
for s in range(size):
    for i in range(n + 1):
        x = fa[i][s]
        if x == 0:
            continue
        for j in range(n + 1 - i):
            h[i + j][s] = (h[i + j][s] + x * fb[j][s]) % MOD
# Undo the Mobius transform and keep only the parts where degrees match
for k in range(n + 1):
    r = h[k]
    for i in range(n):
        bit = 1 << i
        for s in range(size):
            if s & bit:
                r[s] = (r[s] - r[s ^ bit]) % MOD
print(*[h[pc[s]][s] for s in range(size)])
