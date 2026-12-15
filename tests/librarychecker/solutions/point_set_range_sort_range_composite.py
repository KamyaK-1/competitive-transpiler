# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/point_set_range_sort_range_composite
import sys

sys.setrecursionlimit(10000)
MOD = 998244353

data = sys.stdin.buffer.read().split()
n = int(data[0])
q = int(data[1])
pos = 2
init_p = [0] * n
init_a = [0] * n
init_b = [0] * n
for i in range(n):
    init_p[i] = int(data[pos])
    init_a[i] = int(data[pos + 1])
    init_b[i] = int(data[pos + 2])
    pos += 3
# Read the queries first and coordinate-compress the keys (p)
qt = [0] * q
q1 = [0] * q
q2 = [0] * q
q3 = [0] * q
q4 = [0] * q
all_p = init_p[:]
for i in range(q):
    t = int(data[pos])
    qt[i] = t
    if t == 0:
        q1[i] = int(data[pos + 1])
        q2[i] = int(data[pos + 2])
        q3[i] = int(data[pos + 3])
        q4[i] = int(data[pos + 4])
        all_p.append(q2[i])
        pos += 5
    elif t == 1:
        q1[i] = int(data[pos + 1])
        q2[i] = int(data[pos + 2])
        q3[i] = int(data[pos + 3])
        pos += 4
    else:
        q1[i] = int(data[pos + 1])
        q2[i] = int(data[pos + 2])
        pos += 3
sorted_p = sorted(all_p)
rank = {}
for i in range(len(sorted_p)):
    rank[sorted_p[i]] = i
depth = 1
while (1 << depth) < len(sorted_p):
    depth += 1

# Dynamic segment tree (keys are compressed p). Node 0 is empty.
ch0 = [0]
ch1 = [0]
cnt = [0]
asc_a = [1]
asc_b = [0]
desc_a = [1]
desc_b = [0]
free_nodes = []


def new_node():
    if len(free_nodes) > 0:
        x = free_nodes.pop()
        ch0[x] = 0
        ch1[x] = 0
        cnt[x] = 0
        return x
    ch0.append(0)
    ch1.append(0)
    cnt.append(0)
    asc_a.append(1)
    asc_b.append(0)
    desc_a.append(1)
    desc_b.append(0)
    return len(cnt) - 1


def pull(x):
    l = ch0[x]
    r = ch1[x]
    cnt[x] = cnt[l] + cnt[r]
    if l == 0:
        asc_a[x] = asc_a[r]
        asc_b[x] = asc_b[r]
        desc_a[x] = desc_a[r]
        desc_b[x] = desc_b[r]
    elif r == 0:
        asc_a[x] = asc_a[l]
        asc_b[x] = asc_b[l]
        desc_a[x] = desc_a[l]
        desc_b[x] = desc_b[l]
    else:
        # Ascending: apply the smaller key (left) first
        asc_a[x] = asc_a[r] * asc_a[l] % MOD
        asc_b[x] = (asc_a[r] * asc_b[l] + asc_b[r]) % MOD
        # Descending: apply the larger key (right) first
        desc_a[x] = desc_a[l] * desc_a[r] % MOD
        desc_b[x] = (desc_a[l] * desc_b[r] + desc_b[l]) % MOD


def make_leaf_tree(key, a, b):
    root = new_node()
    x = root
    for d in range(depth - 1, -1, -1):
        y = new_node()
        if (key >> d) & 1:
            ch1[x] = y
        else:
            ch0[x] = y
        x = y
    cnt[x] = 1
    asc_a[x] = a
    asc_b[x] = b
    desc_a[x] = a
    desc_b[x] = b
    # Re-aggregate from the bottom up
    path = []
    x = root
    for d in range(depth - 1, -1, -1):
        path.append(x)
        if (key >> d) & 1:
            x = ch1[x]
        else:
            x = ch0[x]
    for i in range(len(path) - 1, -1, -1):
        pull(path[i])
    return root


def split(x, k):
    # Take the k smallest keys as the left tree. (left, right)
    if x == 0 or k <= 0:
        return (0, x)
    if k >= cnt[x]:
        return (x, 0)
    y = new_node()
    if k <= cnt[ch0[x]]:
        pr = split(ch0[x], k)
        ch0[y] = pr[1]
        ch0[x] = pr[0]
        ch1[y] = ch1[x]
        ch1[x] = 0
    else:
        pr = split(ch1[x], k - cnt[ch0[x]])
        ch1[y] = pr[1]
        ch1[x] = pr[0]
    pull(x)
    pull(y)
    return (x, y)


def merge(a, b):
    if a == 0:
        return b
    if b == 0:
        return a
    ch0[a] = merge(ch0[a], ch0[b])
    ch1[a] = merge(ch1[a], ch1[b])
    free_nodes.append(b)
    pull(a)
    return a


# Segment tree over positions (store each run function at the position of its
# head)
size = 1
while size < n:
    size <<= 1
seg_a = [1] * (2 * size)
seg_b = [0] * (2 * size)


def seg_set(i, a, b):
    i += size
    seg_a[i] = a
    seg_b[i] = b
    i >>= 1
    while i >= 1:
        l = 2 * i
        r = 2 * i + 1
        seg_a[i] = seg_a[r] * seg_a[l] % MOD
        seg_b[i] = (seg_a[r] * seg_b[l] + seg_b[r]) % MOD
        i >>= 1


def seg_query(l, r):
    # Composite of the functions on [l, r) applied from left to right
    la = 1
    lb = 0
    ra = 1
    rb = 0
    l += size
    r += size
    while l < r:
        if l & 1:
            # Apply node l after (la, lb)
            na = seg_a[l] * la % MOD
            nb = (seg_a[l] * lb + seg_b[l]) % MOD
            la = na
            lb = nb
            l += 1
        if r & 1:
            r -= 1
            # Apply (ra, rb) after node r
            na = ra * seg_a[r] % MOD
            nb = (ra * seg_b[r] + rb) % MOD
            ra = na
            rb = nb
        l >>= 1
        r >>= 1
    return ((ra * la) % MOD, (ra * lb + rb) % MOD)


# Fenwick tree representing run heads (to find the previous head)
fen = [0] * (n + 2)
LOG = 1
while (1 << LOG) <= n + 1:
    LOG += 1


def fen_add(i, d):
    i += 1
    while i <= n + 1:
        fen[i] += d
        i += i & (-i)


def fen_count(i):
    # Number of run heads in positions 0..i
    i += 1
    s = 0
    while i > 0:
        s += fen[i]
        i -= i & (-i)
    return s


def fen_kth(k):
    # Position of the k-th run head (1-based)
    p = 0
    for d in range(LOG, -1, -1):
        np_ = p + (1 << d)
        if np_ <= n + 1 and fen[np_] < k:
            p = np_
            k -= fen[np_]
    return p


run_end = [0] * (n + 1)
run_tree = [0] * (n + 1)
run_dir = [0] * (n + 1)  # 0 means ascending, 1 means descending


def set_run_function(s):
    root = run_tree[s]
    if run_dir[s] == 0:
        seg_set(s, asc_a[root], asc_b[root])
    else:
        seg_set(s, desc_a[root], desc_b[root])


for i in range(n):
    run_end[i] = i + 1
    run_tree[i] = make_leaf_tree(rank[init_p[i]], init_a[i], init_b[i])
    run_dir[i] = 0
    fen_add(i, 1)
    seg_a[size + i] = init_a[i]
    seg_b[size + i] = init_b[i]
for i in range(size - 1, 0, -1):
    seg_a[i] = seg_a[2 * i + 1] * seg_a[2 * i] % MOD
    seg_b[i] = (seg_a[2 * i + 1] * seg_b[2 * i] + seg_b[2 * i + 1]) % MOD


def split_at(p):
    if p <= 0 or p >= n:
        return
    s = fen_kth(fen_count(p))
    if s == p:
        return
    e = run_end[s]
    root = run_tree[s]
    left_size = p - s
    if run_dir[s] == 0:
        pr = split(root, left_size)
        left = pr[0]
        right = pr[1]
    else:
        pr = split(root, cnt[root] - left_size)
        left = pr[1]
        right = pr[0]
    run_end[s] = p
    run_tree[s] = left
    run_end[p] = e
    run_tree[p] = right
    run_dir[p] = run_dir[s]
    fen_add(p, 1)
    set_run_function(s)
    set_run_function(p)


out = []
for qi in range(q):
    t = qt[qi]
    if t == 0:
        i = q1[qi]
        split_at(i)
        split_at(i + 1)
        run_tree[i] = make_leaf_tree(rank[q2[qi]], q3[qi], q4[qi])
        run_dir[i] = 0
        run_end[i] = i + 1
        seg_set(i, q3[qi], q4[qi])
    elif t == 1:
        l = q1[qi]
        r = q2[qi]
        x = q3[qi]
        split_at(l)
        split_at(r)
        fa, fb = seg_query(l, r)
        out.append((fa * x + fb) % MOD)
    else:
        l = q1[qi]
        r = q2[qi]
        split_at(l)
        split_at(r)
        acc = 0
        s = l
        while s < r:
            e = run_end[s]
            acc = merge(acc, run_tree[s])
            if s != l:
                fen_add(s, -1)
                seg_set(s, 1, 0)
            s = e
        run_tree[l] = acc
        run_end[l] = r
        run_dir[l] = 0 if t == 2 else 1
        set_run_function(l)
print("\n".join(map(str, out)))
