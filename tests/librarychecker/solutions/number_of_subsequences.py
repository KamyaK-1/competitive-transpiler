# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/number_of_subsequences
import sys

input = sys.stdin.readline

MOD = 998244353

n = int(input())
a = list(map(int, input().split()))
# Number of distinct subsequences (including the empty sequence). Subtract, as
# duplicates, the count just before the previous occurrence of the same value.
cur = 1
prev = {}
for x in a:
    new = (2 * cur - prev.get(x, 0)) % MOD
    prev[x] = cur
    cur = new
print((cur - 1) % MOD)
