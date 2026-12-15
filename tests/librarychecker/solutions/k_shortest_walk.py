# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/k_shortest_walk
import sys

input = sys.stdin.readline

import heapq
import sys

data = sys.stdin.buffer.read().split()
n = int(data[0])
m = int(data[1])
s = int(data[2])
t = int(data[3])
k = int(data[4])
ea = [0] * m
eb = [0] * m
ec = [0] * m
radj = [[] for _ in range(n)]  # reversed edges: (a, c, edge index) in radj[b]
for i in range(m):
    ea[i] = int(data[5 + 3 * i])
    eb[i] = int(data[6 + 3 * i])
    ec[i] = int(data[7 + 3 * i])
    radj[eb[i]].append((ea[i], ec[i], i))

INF = 1 << 60
dist = [INF] * n
nxt = [-1] * n  # edge out of v in the shortest-path tree
dist[t] = 0
pq = [(0, t)]
order = []  # settled order
done = [False] * n
while pq:
    d, v = heapq.heappop(pq)
    if done[v]:
        continue
    done[v] = True
    order.append(v)
    for a, c, e in radj[v]:
        nd = d + c
        if nd < dist[a]:
            dist[a] = nd
            nxt[a] = e
            heapq.heappush(pq, (nd, a))

if dist[s] == INF:
    print("\n".join(["-1"] * k))
    sys.exit()

# Persistent leftist heap; nodes are non-tree edges (detour edges), keyed by the
# extra length via that edge
key = [0]
lc = [0]
rc = [0]
rnk = [0]
tgt = [0]  # destination vertex of the edge


def new_node(kv, l, r, rk, tv):
    key.append(kv)
    lc.append(l)
    rc.append(r)
    rnk.append(rk)
    tgt.append(tv)
    return len(key) - 1


def merge(a, b):
    # Merge a and b without modifying them, returning the new root
    if a == 0:
        return b
    if b == 0:
        return a
    if key[a] > key[b]:
        a, b = b, a
    r = merge(rc[a], b)
    l = lc[a]
    if rnk[l] < rnk[r]:
        l, r = r, l
    return new_node(key[a], l, r, rnk[r] + 1, tgt[a])


own = [0] * n
for e in range(m):
    a = ea[e]
    b = eb[e]
    if dist[a] == INF or dist[b] == INF or nxt[a] == e:
        continue
    own[a] = merge(own[a], new_node(ec[e] + dist[b] - dist[a], 0, 0, 1, b))

final = [0] * n
for v in order:
    if v == t:
        final[v] = own[v]
    else:
        final[v] = merge(own[v], final[eb[nxt[v]]])

out = [dist[s]]
cand = []
if final[s]:
    heapq.heappush(cand, (dist[s] + key[final[s]], final[s]))
while len(out) < k and cand:
    cost, x = heapq.heappop(cand)
    out.append(cost)
    if lc[x]:
        heapq.heappush(cand, (cost - key[x] + key[lc[x]], lc[x]))
    if rc[x]:
        heapq.heappush(cand, (cost - key[x] + key[rc[x]], rc[x]))
    f = final[tgt[x]]
    if f:
        heapq.heappush(cand, (cost + key[f], f))
while len(out) < k:
    out.append(-1)
print("\n".join(map(str, out)))
