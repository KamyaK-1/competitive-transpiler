# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/discrete_logarithm_mod
import sys
from math import gcd, isqrt

input = sys.stdin.readline


def solve(x, y, m):
    # Smallest k with x^k ≡ y (mod m), or -1 if none (baby-step giant-step; x
    # and m need not be coprime)
    x %= m
    y %= m
    if y == 1 % m:
        return 0
    count = 0
    d = 1 % m
    while True:
        g = gcd(x, m)
        if g == 1:
            break
        if y % g != 0:
            return -1
        y //= g
        m //= g
        count += 1
        d = d * (x // g) % m
        if d == y % m:
            return count
    # Now gcd(x, m) = 1; solve d * x^t ≡ y (mod m)
    n = isqrt(m) + 1
    baby = {}
    cur = y % m
    for j in range(n):
        baby[cur] = j
        cur = cur * x % m
    step = pow(x, n, m)
    cur = d
    for i in range(1, n + 1):
        cur = cur * step % m
        if cur in baby:
            return i * n - baby[cur] + count
    return -1


t = int(input())
out = []
for _ in range(t):
    x, y, m = map(int, input().split())
    out.append(solve(x, y, m))
print("\n".join(map(str, out)))
