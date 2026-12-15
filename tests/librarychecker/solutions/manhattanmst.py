# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/manhattanmst
import sys
from bisect import bisect_left

input = sys.stdin.readline

n = int(input())
px = []
py = []
for _ in range(n):
    x, y = map(int, input().split())
    px.append(x)
    py.append(y)

edges = []


def add_edges(xs, ys):
    # For each point i, create an edge to the point j with minimum x + y in the
    # region where x >= x_i and y - x >= (y - x)_i (a sector from 45 to 90
    # degrees)
    order = sorted(range(n), key=lambda i: (-xs[i], -ys[i]))
    keys = sorted(set(ys[i] - xs[i] for i in range(n)))
    k = len(keys)
    # Reverse the indices so suffix minima are obtained with a Fenwick tree over
    # prefixes
    inf = 4 * 10**18
    best_val = [inf] * (k + 1)
    best_idx = [-1] * (k + 1)
    for i in order:
        key = ys[i] - xs[i]
        pos = k - bisect_left(keys, key)  # larger key means smaller position
        # minimum over positions 1..pos (keys >= threshold)
        j = pos
        bv = inf
        bi = -1
        while j > 0:
            if best_val[j] < bv:
                bv = best_val[j]
                bi = best_idx[j]
            j -= j & -j
        if bi != -1:
            edges.append((bv - (xs[i] + ys[i]), i, bi))
        value = xs[i] + ys[i]
        j = pos
        while j <= k:
            if value < best_val[j]:
                best_val[j] = value
                best_idx[j] = i
            j += j & -j


add_edges(px, py)
add_edges(py, px)
add_edges([-x for x in px], py)
add_edges(py, [-x for x in px])
edges.sort()

parent = list(range(n))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


total = 0
chosen = []
for d, u, v in edges:
    ru = find(u)
    rv = find(v)
    if ru != rv:
        parent[ru] = rv
        total += abs(px[u] - px[v]) + abs(py[u] - py[v])
        chosen.append((u, v))
print(total)
for u, v in chosen:
    print(u, v)
