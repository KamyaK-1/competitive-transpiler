# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/counting_c4
import sys

data = sys.stdin.buffer.read().split()
n = int(data[0])
m = int(data[1])
eu = [0] * m
ev = [0] * m
pair_id = {}  # deduplicated vertex pair -> index
mult = []
edge_pair = [-1] * m  # pair index per edge (-1 for a self-loop)
for i in range(m):
    u = int(data[2 + 2 * i])
    v = int(data[3 + 2 * i])
    eu[i] = u
    ev[i] = v
    if u == v:
        continue
    key = u * n + v if u < v else v * n + u
    pid = pair_id.get(key, -1)
    if pid == -1:
        pid = len(mult)
        pair_id[key] = pid
        mult.append(0)
    mult[pid] += 1
    edge_pair[i] = pid
num_pairs = len(mult)
pair_a = [0] * num_pairs
pair_b = [0] * num_pairs
deg = [0] * n
for key in pair_id:
    pid = pair_id[key]
    a = key // n
    b = key % n
    pair_a[pid] = a
    pair_b[pid] = b
    deg[a] += 1
    deg[b] += 1

# Rank vertices by degree (number of distinct neighbors), ascending
order = sorted(range(n), key=lambda v: (deg[v], v))
rank = [0] * n
for i in range(n):
    rank[order[i]] = i
# Sort adjacency lists by neighbor rank ascending (can stop when the rank gets
# large)
adj_to = [[] for _ in range(n)]
adj_pid = [[] for _ in range(n)]
by_vertex = [[] for _ in range(n)]
for pid in range(num_pairs):
    by_vertex[pair_a[pid]].append(pid)
    by_vertex[pair_b[pid]].append(pid)
for v in order:
    for pid in by_vertex[v]:
        w = pair_a[pid] + pair_b[pid] - v
        adj_to[w].append(v)
        adj_pid[w].append(pid)

# Count 4-cycles by their highest-ranked vertex u and the opposite vertex w
# The weight of path u -> x -> w is mult(u, x) * mult(x, w); two such paths
# (with distinct intermediate vertices x, y) form a cycle
contribution = [0] * num_pairs
cnt = [0] * n
for u in range(n):
    ru = rank[u]
    touched = []
    # First pass: sum of path weights per w
    xs = adj_to[u]
    xp = adj_pid[u]
    for k in range(len(xs)):
        x = xs[k]
        if rank[x] >= ru:
            break
        mux = mult[xp[k]]
        ws = adj_to[x]
        wp = adj_pid[x]
        for t in range(len(ws)):
            w = ws[t]
            if rank[w] >= ru:
                break
            if w == u:
                continue
            if cnt[w] == 0:
                touched.append(w)
            cnt[w] += mux * mult[wp[t]]
    if len(touched) == 0:
        continue
    # Second pass: add the weights of the other paths
    for k in range(len(xs)):
        x = xs[k]
        if rank[x] >= ru:
            break
        pu = xp[k]
        mux = mult[pu]
        ws = adj_to[x]
        wp = adj_pid[x]
        for t in range(len(ws)):
            w = ws[t]
            if rank[w] >= ru:
                break
            if w == u:
                continue
            mxw = mult[wp[t]]
            others = cnt[w] - mux * mxw
            if others != 0:
                contribution[pu] += mxw * others
                contribution[wp[t]] += mux * others
    for w in touched:
        cnt[w] = 0
out = []
for i in range(m):
    if edge_pair[i] == -1:
        out.append(0)
    else:
        out.append(contribution[edge_pair[i]])
print(*out)
