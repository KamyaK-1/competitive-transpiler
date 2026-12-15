# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/directedmst
import sys

input = sys.stdin.readline

n, m, root = map(int, input().split())
src = [0] * m
dst = [0] * m
weight = [0] * m
for i in range(m):
    a, b, c = map(int, input().split())
    src[i] = a
    dst[i] = b
    weight[i] = c

# Skew heap (with lazy addition); node numbers are edge numbers + 1, and 0 is
# empty
key = [0] * (m + 1)
lazy = [0] * (m + 1)
left = [0] * (m + 1)
right = [0] * (m + 1)
for i in range(m):
    key[i + 1] = weight[i]


def push(x):
    z = lazy[x]
    if z != 0:
        l = left[x]
        r = right[x]
        if l != 0:
            key[l] += z
            lazy[l] += z
        if r != 0:
            key[r] += z
            lazy[r] += z
        lazy[x] = 0


def meld(a, b):
    if a == 0:
        return b
    if b == 0:
        return a
    nodes = []
    while a != 0 and b != 0:
        if key[a] > key[b]:
            a, b = b, a
        push(a)
        nodes.append(a)
        a = right[a]
    tail = a if a != 0 else b
    for x in reversed(nodes):
        right[x] = tail
        left[x], right[x] = right[x], left[x]
        tail = x
    return tail


def pop(x):
    push(x)
    return meld(left[x], right[x])


heap = [0] * (2 * n)
for i in range(m):
    heap[dst[i]] = meld(heap[dst[i]], i + 1)

# Merging components (assign a new number >= n on each merge)
parent = list(range(2 * n))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


state = [0] * (2 * n)  # 0: unvisited, 1: on the current path, 2: settled
state[root] = 2
chosen = [-1] * (2 * n)  # incoming edge chosen by the component
members = {}  # contracted component -> list of components it contains
count = n
for s in range(n):
    if state[find(s)] != 0:
        continue
    path = []
    cur = find(s)
    while state[cur] != 2:
        state[cur] = 1
        path.append(cur)
        # the minimum incoming edge to cur coming from outside the component
        while True:
            top = heap[cur]
            if top == 0:
                break
            e = top - 1
            heap[cur] = pop(top)
            if find(src[e]) != cur:
                break
        if top == 0:
            # unreachable from the root (does not happen for problem inputs)
            break
        k = key[top]
        chosen[cur] = e
        # Decrease the remaining edges' weights by k
        h = heap[cur]
        if h != 0:
            key[h] -= k
            lazy[h] -= k
        nxt = find(src[e])
        if state[nxt] == 1:
            # A cycle formed; merge the path from nxt onward into one component
            new = count
            count += 1
            group = []
            merged_heap = 0
            while True:
                c = path.pop()
                group.append(c)
                merged_heap = meld(merged_heap, heap[c])
                parent[c] = new
                if c == nxt:
                    break
            members[new] = group
            heap[new] = merged_heap
            # At the start of the next iteration, new is added to path with
            # state 1
            cur = new
        else:
            cur = nxt
    for c in path:
        state[c] = 2

# Reconstruction: assign the chosen edges from outer components inward
# In tree-visit order, represent each component's original vertices as an
# interval
tin = [0] * (2 * n)
tout = [0] * (2 * n)
timer = 0
tops = [c for c in range(count) if parent[c] == c]
for t in tops:
    stack = [(t, 0)]
    while stack:
        v, i = stack.pop()
        if i == 0:
            tin[v] = timer
            if v < n:
                timer += 1
        kids = members.get(v, [])
        if i < len(kids):
            stack.append((v, i + 1))
            stack.append((kids[i], 0))
        else:
            tout[v] = timer
final = [-1] * (2 * n)
for t in tops:
    if t != root:
        final[t] = chosen[t]
for v in range(count - 1, n - 1, -1):
    e = final[v]
    h = dst[e]
    for c in members[v]:
        if tin[c] <= tin[h] < tout[c]:
            final[c] = e
        else:
            final[c] = chosen[c]

total = 0
par = [0] * n
par[root] = root
for v in range(n):
    if v != root:
        e = final[v]
        total += weight[e]
        par[v] = src[e]
print(total)
print(*par)
