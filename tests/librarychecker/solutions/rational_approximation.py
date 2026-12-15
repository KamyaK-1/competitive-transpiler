# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/rational_approximation
import sys

input = sys.stdin.readline


from math import gcd

t = int(input())
out = []
for _ in range(t):
    n, x, y = map(int, input().split())
    g = gcd(x, y)
    x //= g
    y //= g
    if x <= n and y <= n:
        out.append(f"{x} {y} {x} {y}")
        continue
    # Descend the Stern-Brocot tree in bulk while numerator and denominator stay
    # at most n. lo <= x / y <= hi
    a, b = 0, 1
    c, d = 1, 0
    while True:
        moved = False
        # Advance lo as far as possible toward hi: the largest t with lo + t *
        # hi <= x / y
        den = c * y - x * d
        if den > 0:
            t1 = (x * b - a * y) // den
            if c > 0:
                t1 = min(t1, (n - a) // c)
            if d > 0:
                t1 = min(t1, (n - b) // d)
            if t1 > 0:
                a += t1 * c
                b += t1 * d
                moved = True
        # Advance hi as far as possible toward lo: the largest t with hi + t *
        # lo >= x / y
        den = x * b - a * y
        if den > 0:
            t2 = (c * y - x * d) // den
            if a > 0:
                t2 = min(t2, (n - c) // a)
            if b > 0:
                t2 = min(t2, (n - d) // b)
            if t2 > 0:
                c += t2 * a
                d += t2 * b
                moved = True
        if not moved:
            break
    out.append(f"{a} {b} {c} {d}")
print("\n".join(out))
