# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/dynamic_tree_vertex_add_subtree_sum
import sys

input = sys.stdin.readline

n, q = map(int, input().split())
a = list(map(int, input().split()))

# Link-Cut tree maintaining subtree sums of virtual children (children not on
# the preferred path)
ch0 = [0] * (n + 1)
ch1 = [0] * (n + 1)
par = [0] * (n + 1)
rev = [False] * (n + 1)
val = [0] + a
virt = [0] * (n + 1)  # subtree sum of virtual children
total = [0] + a  # values in own splay subtree + hanging virtual subtrees


def is_root(x):
    p = par[x]
    return p == 0 or (ch0[p] != x and ch1[p] != x)


def push(x):
    if rev[x]:
        ch0[x], ch1[x] = ch1[x], ch0[x]
        if ch0[x] != 0:
            rev[ch0[x]] = not rev[ch0[x]]
        if ch1[x] != 0:
            rev[ch1[x]] = not rev[ch1[x]]
        rev[x] = False


def update(x):
    total[x] = total[ch0[x]] + total[ch1[x]] + val[x] + virt[x]


def rotate(x):
    p = par[x]
    g = par[p]
    if not is_root(p):
        if ch0[g] == p:
            ch0[g] = x
        else:
            ch1[g] = x
    par[x] = g
    if ch0[p] == x:
        ch0[p] = ch1[x]
        if ch1[x] != 0:
            par[ch1[x]] = p
        ch1[x] = p
    else:
        ch1[p] = ch0[x]
        if ch0[x] != 0:
            par[ch0[x]] = p
        ch0[x] = p
    par[p] = x
    update(p)
    update(x)


def splay(x):
    stack = [x]
    y = x
    while not is_root(y):
        y = par[y]
        stack.append(y)
    for z in reversed(stack):
        push(z)
    while not is_root(x):
        p = par[x]
        if not is_root(p):
            g = par[p]
            if (ch0[g] == p) == (ch0[p] == x):
                rotate(p)
            else:
                rotate(x)
        rotate(x)


def access(x):
    last = 0
    y = x
    while y != 0:
        splay(y)
        # Make the right child (the rest of the current path) a virtual child,
        # and last a real child
        virt[y] += total[ch1[y]] - total[last]
        ch1[y] = last
        update(y)
        last = y
        y = par[y]
    splay(x)


def make_root(x):
    access(x)
    rev[x] = not rev[x]
    push(x)


def link(u, v):
    make_root(u)
    access(v)
    par[u] = v
    virt[v] += total[u]
    update(v)


def cut(u, v):
    make_root(u)
    access(v)
    ch0[v] = 0
    par[u] = 0
    update(v)


for _ in range(n - 1):
    u, v = map(int, input().split())
    link(u + 1, v + 1)

out = []
for _ in range(q):
    t = input().split()
    if t[0] == "0":
        cut(int(t[1]) + 1, int(t[2]) + 1)
        link(int(t[3]) + 1, int(t[4]) + 1)
    elif t[0] == "1":
        p = int(t[1]) + 1
        access(p)
        val[p] += int(t[2])
        update(p)
    else:
        v = int(t[1]) + 1
        p = int(t[2]) + 1
        # With p as root, the sum of v's subtree (p is the parent); cut edge (v,
        # p) and take the sum on v's side
        make_root(p)
        access(v)
        # v is a child of root p; after access, v's virtual children's sum + v's
        # value is v's subtree sum
        out.append(val[v] + virt[v])
print("\n".join(map(str, out)))
