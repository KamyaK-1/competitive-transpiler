# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/min_of_mod_of_linear
import sys

input = sys.stdin.readline


def first_in_range(m, a, l, r):
    # Smallest x >= 0 with l <= (a * x) mod m <= r (0 <= l <= r < m); -1 if none
    if l == 0:
        return 0
    a %= m
    if a == 0:
        return -1
    k = (l + a - 1) // a
    if a * k <= r:
        return k
    y = first_in_range(a, m % a, a - r % a, a - l % a)
    if y == -1:
        return -1
    return (l + m * y + a - 1) // a


def min_mod_linear(n, m, a, b):
    # min_{0 <= x < n} (a x + b) mod m; search by skipping together over
    # positions where the value improves
    a %= m
    v = b % m
    x = 0
    while v > 0 and x < n - 1:
        d = first_in_range(m, a, m - v, m - 1)
        if d == -1 or x + d > n - 1:
            break
        # Advancing by d decreases the value by delta
        delta = m - a * d % m
        t = min(v // delta, (n - 1 - x) // d)
        v -= t * delta
        x += t * d
    return v


t = int(input())
out = []
for _ in range(t):
    n, m, a, b = map(int, input().split())
    out.append(min_mod_linear(n, m, a, b))
print("\n".join(map(str, out)))
