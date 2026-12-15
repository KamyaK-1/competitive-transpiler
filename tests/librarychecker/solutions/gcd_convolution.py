# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/gcd_convolution
import sys

input = sys.stdin.readline

MOD = 998244353

n = int(input())
a = [0] + list(map(int, input().split()))
b = [0] + list(map(int, input().split()))

# Sum over multiples: A[k] = sum_{k | i} a[i]
for k in range(1, n + 1):
    sa = 0
    sb = 0
    for i in range(k, n + 1, k):
        sa += a[i]
        sb += b[i]
    a[k] = sa % MOD
    b[k] = sb % MOD
# C[k] = A[k] * B[k] (pairs whose gcd is a multiple of k); convert back with the
# inverse multiple-sum transform
c = [a[k] * b[k] % MOD for k in range(n + 1)]
for k in range(n, 0, -1):
    for i in range(2 * k, n + 1, k):
        c[k] -= c[i]
    c[k] %= MOD
print(*c[1:])
