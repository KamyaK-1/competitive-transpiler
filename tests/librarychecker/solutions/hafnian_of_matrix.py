# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/hafnian_of_matrix
import sys

sys.setrecursionlimit(10000)
MOD = 998244353

data = sys.stdin.buffer.read().split()
n = int(data[0])
a = [[int(data[1 + i * n + j]) for j in range(n)] for i in range(n)]
deg = n // 2 + 1  # degrees < deg; coeff. of x^(n/2) is the answer


def mul_shift_add(c, p, q):
    # c += x * p * q (drop terms of degree at least deg)
    for i in range(deg):
        pi = p[i]
        if pi == 0:
            continue
        for j in range(deg - i - 1):
            c[i + j + 1] = (c[i + j + 1] + pi * q[j]) % MOD


def hafnian_poly(b):
    # b[i][j] (j < i) is a polynomial in x representing the edge between
    # vertices i and j.
    # Remove the last two vertices x, y and recurse on the rest in two ways
    if len(b) == 0:
        ret = [0] * deg
        ret[0] = 1
        return ret
    x = b[-1]
    y = b[-2]
    rest = b[:-2]
    m = len(rest)
    ret = [0] * deg
    zero = hafnian_poly(rest)
    for i in range(deg):
        ret[i] = (MOD - zero[i]) % MOD
    updated = []
    for i in range(m):
        row = []
        for j in range(i):
            c = rest[i][j][:]
            mul_shift_add(c, x[i], y[j])
            mul_shift_add(c, y[i], x[j])
            row.append(c)
        updated.append(row)
    everything = hafnian_poly(updated)
    mul_shift_add(ret, x[m], everything)
    for i in range(deg):
        ret[i] = (ret[i] + everything[i]) % MOD
    return ret


matrix = []
for i in range(n):
    row = []
    for j in range(i):
        poly = [0] * deg
        poly[0] = a[i][j]
        row.append(poly)
    matrix.append(row)
print(hafnian_poly(matrix)[deg - 1])
