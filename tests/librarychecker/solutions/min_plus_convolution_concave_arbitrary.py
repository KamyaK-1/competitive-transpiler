# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/min_plus_convolution_concave_arbitrary
import sys

data = sys.stdin.buffer.read().split()
n = int(data[0])
m = int(data[1])
a = [int(data[2 + i]) for i in range(n)]
b = [int(data[2 + n + j]) for j in range(m)]
INF = 1 << 62
# Pad b's length to a multiple of n (with huge values, so the padding does not
# affect the answer)
m_pad = (m + n - 1) // n * n
for j in range(m, m_pad):
    b.append(1 << 60)
c = [INF] * (m_pad + n)


def rect(k_lo, k_hi, j_lo, j_hi):
    # For row k (k_lo <= k < k_hi) and column j (j_lo <= j < j_hi), the value is
    # b[j] + a[k - j].
    # Since a is concave, the j minimizing each row is non-increasing in k
    # (monotone)
    stack = [(k_lo, k_hi, j_lo, j_hi)]
    while stack:
        rl, rh, cl, ch = stack.pop()
        if rl >= rh:
            continue
        mid = (rl + rh) // 2
        best = INF
        bj = cl
        for j in range(cl, ch):
            v = b[j] + a[mid - j]
            if v < best:
                best = v
                bj = j
        if best < c[mid]:
            c[mid] = best
        stack.append((rl, mid, bj, ch))
        stack.append((mid + 1, rh, cl, bj + 1))


def lower(lo, hi):
    # Pairs (k, j) in the same range [lo, hi) with j <= k
    stack = [(lo, hi)]
    while stack:
        l, h = stack.pop()
        if h - l == 1:
            v = b[l] + a[0]
            if v < c[l]:
                c[l] = v
            continue
        mid = (l + h) // 2
        rect(mid, h, l, mid)
        stack.append((l, mid))
        stack.append((mid, h))


def upper(lo, hi):
    # Pairs in the same range [lo, hi) with k' < j; k = k' + n
    stack = [(lo, hi)]
    while stack:
        l, h = stack.pop()
        if h - l <= 1:
            continue
        mid = (l + h) // 2
        # Rows are k = k' + n (l <= k' < mid); columns are j (mid <= j < h)
        rect(l + n, mid + n, mid, h)
        stack.append((l, mid))
        stack.append((mid, h))


s = 0
while s < m_pad:
    e = s + n
    lower(s, e)
    upper(s, e)
    s += n
print(*c[: n + m - 1])
