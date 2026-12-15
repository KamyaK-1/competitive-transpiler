# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/st_numbering
import sys

input = sys.stdin.readline

t = int(input())
out = []
for _ in range(t):
    n, m, s, tt = map(int, input().split())
    adj = [[] for _ in range(n)]
    for i in range(m):
        u, v = map(int, input().split())
        adj[u].append((v, i))
        adj[v].append((u, i))
    # Treat edge (s, t) as present even if absent (a virtual edge numbered m)
    adj[s].append((tt, m))
    adj[tt].append((s, m))

    # Depth-first search. Start from s and go to t first. pre is the preorder
    # number; low is the vertex with the smallest preorder number reachable by a
    # back edge.
    pre = [-1] * n
    low = list(range(n))
    parent = [-1] * n
    parent_edge = [-1] * n
    order = []
    pre[s] = 0
    order.append(s)
    # Reorder the adjacency of s so that t comes first
    adj[s].sort(key=lambda e: 0 if e[0] == tt else 1)
    stack = [(s, 0)]
    while stack:
        v, i = stack.pop()
        if i < len(adj[v]):
            stack.append((v, i + 1))
            w, e = adj[v][i]
            if e == parent_edge[v]:
                continue
            if pre[w] == -1:
                pre[w] = len(order)
                order.append(w)
                parent[w] = v
                parent_edge[w] = e
                stack.append((w, 0))
            elif pre[w] < pre[low[v]]:
                low[v] = w
        else:
            p = parent[v]
            if p != -1 and pre[low[v]] < pre[low[p]]:
                low[p] = low[v]
    if len(order) != n:
        out.append("No")
        continue
    # Insert vertices into the linked list in preorder. The sign of s is -, and
    # the others are decided at insertion time.
    prev = [-1] * n
    nxt = [-1] * n
    sign = [0] * n
    nxt[s] = tt
    prev[tt] = s
    sign[s] = -1
    for v in order:
        if v == s or v == tt:
            continue
        p = parent[v]
        if sign[low[v]] == -1:
            # Insert immediately before p
            q = prev[p]
            prev[v] = q
            nxt[v] = p
            prev[p] = v
            if q != -1:
                nxt[q] = v
            sign[p] = 1
        else:
            # Insert immediately after p
            r = nxt[p]
            nxt[v] = r
            prev[v] = p
            nxt[p] = v
            if r != -1:
                prev[r] = v
            sign[p] = -1
    # Number them in order from the head
    p_num = [-1] * n
    cur = s
    k = 0
    while cur != -1:
        p_num[cur] = k
        k += 1
        cur = nxt[cur]
    # Check: using only real edges directed from smaller to larger numbers,
    # whether s reaches all vertices and all vertices reach t
    ok = k == n and p_num[s] == 0 and p_num[tt] == n - 1
    if ok:
        for forward in (True, False):
            start = s if forward else tt
            seen = [False] * n
            seen[start] = True
            queue = [start]
            for v in queue:
                for w, e in adj[v]:
                    if e == m:
                        continue
                    if (p_num[w] > p_num[v]) == forward and p_num[w] != p_num[v] and not seen[w]:
                        seen[w] = True
                        queue.append(w)
            if len(queue) != n:
                ok = False
                break
    if ok:
        out.append("Yes")
        out.append(" ".join(map(str, p_num)))
    else:
        out.append("No")
print("\n".join(out))
