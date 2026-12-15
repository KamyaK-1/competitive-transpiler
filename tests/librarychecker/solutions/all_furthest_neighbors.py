# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/all_furthest_neighbors
import sys

input = sys.stdin.readline

import sys

data = sys.stdin.buffer.read().split()
t = int(data[0])
pos = 1
out = []
for _ in range(t):
    n = int(data[pos])
    pos += 1
    xs = [0] * (2 * n)
    ys = [0] * (2 * n)
    for i in range(n):
        xs[i] = xs[i + n] = int(data[pos])
        ys[i] = ys[i + n] = int(data[pos + 1])
        pos += 2
    # The index of the farthest vertex from vertex i (in the doubled array,
    # between i+1 and i+n-1 inclusive) increases monotonically with i
    best = [0] * n
    stack = [(0, n - 1, 1, 2 * n - 2)]
    while stack:
        ilo, ihi, jlo, jhi = stack.pop()
        if ilo > ihi:
            continue
        mid = (ilo + ihi) // 2
        lo = max(jlo, mid + 1)
        hi = min(jhi, mid + n - 1)
        bj = lo
        bd = -1
        mx = xs[mid]
        my = ys[mid]
        for j in range(lo, hi + 1):
            dx = xs[j] - mx
            dy = ys[j] - my
            d = dx * dx + dy * dy
            if d >= bd:  # On a tie, choose the larger index
                bd = d
                bj = j
        best[mid] = bj % n
        stack.append((ilo, mid - 1, jlo, bj))
        stack.append((mid + 1, ihi, bj, jhi))
    out.append(" ".join(map(str, best)))
print("\n".join(out))
