# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/enumerate_palindromes
import sys

s = sys.stdin.readline().strip()

# Manacher's method: find radii in the string with separators inserted between
# characters
t = "#" + "#".join(s) + "#"
m = len(t)
rad = [0] * m
c = r = 0
for i in range(m):
    if i < r:
        rad[i] = min(r - i, rad[2 * c - i])
    while i - rad[i] - 1 >= 0 and i + rad[i] + 1 < m and t[i - rad[i] - 1] == t[i + rad[i] + 1]:
        rad[i] += 1
    if i + rad[i] > r:
        c, r = i, i + rad[i]
print(*rad[1:-1])
