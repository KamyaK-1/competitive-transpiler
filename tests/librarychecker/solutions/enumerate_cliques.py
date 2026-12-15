# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/enumerate_cliques
import sys

input = sys.stdin.readline

MOD = 998244353

n, m = map(int, input().split())
x = list(map(int, input().split()))
edges = []
deg = [0] * n
for _ in range(m):
    u, v = map(int, input().split())
    edges.append((u, v))
    deg[u] += 1
    deg[v] += 1

# Orient each edge from the smaller to the larger endpoint in (degree, vertex)
# order; cliques are listed in orientation order and counted once each
out_adj = [set() for _ in range(n)]
for u, v in edges:
    if (deg[u], u) < (deg[v], v):
        out_adj[u].add(v)
    else:
        out_adj[v].add(u)

total = 0
for s in range(n):
    # Cliques whose first vertex is s; candidates are the endpoints of edges out
    # of s
    stack = [(s, x[s], list(out_adj[s]))]
    while stack:
        v, prod, cands = stack.pop()
        total += prod
        for w in cands:
            # Advance to the next vertex w; remaining candidates are endpoints
            # of edges out of w (orientation order makes the clique listing
            # unique)
            next_cands = [u for u in cands if u in out_adj[w]]
            stack.append((w, prod * x[w] % MOD, next_cands))
print(total % MOD)
