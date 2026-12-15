# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/counting_primes
import sys
from math import isqrt

n = int(sys.stdin.readline())
r = isqrt(n)

# Lucy_Hedgehog method; small[i]: number of primes <= i, large[i]: number of
# primes <= n // i (intermediate sieve values)
small = [i - 1 for i in range(r + 1)]
small[0] = 0
large = [0] * (r + 1)
for i in range(1, r + 1):
    large[i] = n // i - 1

for p in range(2, r + 1):
    if small[p] == small[p - 1]:
        continue
    pc = small[p - 1]
    p2 = p * p
    for i in range(1, min(r, n // p2) + 1):
        d = i * p
        if d <= r:
            large[i] -= large[d] - pc
        else:
            large[i] -= small[n // d] - pc
    for i in range(r, p2 - 1, -1):
        small[i] -= small[i // p] - pc
print(large[1])
