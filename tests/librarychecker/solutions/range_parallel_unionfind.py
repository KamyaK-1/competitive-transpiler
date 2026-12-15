# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/range_parallel_unionfind
import sys

input = sys.stdin.readline

MOD = 998244353

n, q = map(int, input().split())
x = list(map(int, input().split()))

# Union-find with doubling layers. A union (u, v) at layer t merges [u, u + 2^t)
# and [v, v + 2^t) position by position.
LOG = max(1, n.bit_length())
parent = [list(range(n)) for _ in range(LOG)]
size = [[1] * n for _ in range(LOG)]
# Per-component sums at layer 0 (sums of x). X = sum_{i<j, in the same
# component} x_i x_j
comp_sum = x[:]
total = 0


def find(layer, v):
    p = parent[layer]
    while p[v] != v:
        p[v] = p[p[v]]
        v = p[v]
    return v


def union(layer, u, v):
    global total
    stack = [(layer, u, v)]
    while stack:
        t, a, b = stack.pop()
        ra = find(t, a)
        rb = find(t, b)
        if ra == rb:
            continue
        sz = size[t]
        if sz[ra] < sz[rb]:
            ra, rb = rb, ra
        parent[t][rb] = ra
        sz[ra] += sz[rb]
        if t == 0:
            total = (total + comp_sum[ra] * comp_sum[rb]) % MOD
            comp_sum[ra] = (comp_sum[ra] + comp_sum[rb]) % MOD
        else:
            half = 1 << (t - 1)
            stack.append((t - 1, a, b))
            stack.append((t - 1, a + half, b + half))


out = []
for _ in range(q):
    k, a, b = map(int, input().split())
    if k > 0:
        t = k.bit_length() - 1
        union(t, a, b)
        if (1 << t) != k:
            union(t, a + k - (1 << t), b + k - (1 << t))
    out.append(total)
print("\n".join(map(str, out)))
