# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/static_rectangle_add_rectangle_sum
import sys

input = sys.stdin.readline


from bisect import bisect_left

MOD = 998244353

n, q = map(int, input().split())
rects = []
for _ in range(n):
    l, d, r, u, wt = map(int, input().split())
    rects.append((l, d, r, u, wt))
queries = []
for _ in range(q):
    l, d, r, u = map(int, input().split())
    queries.append((l, d, r, u))

ys = sorted(set([d for _, d, _, _, _ in rects] + [u for _, _, _, u, _ in rects]))
m = len(ys)
# Hold signed weight sums at each point (by y-coordinate) in four kinds of
# Fenwick trees
ta = [0] * (m + 1)
tb = [0] * (m + 1)
tc = [0] * (m + 1)
td = [0] * (m + 1)


def point_add(y, sign, wt, dax, dbx):
    i = bisect_left(ys, y) + 1
    sw = sign * wt % MOD
    va = sw * dax % MOD
    vb = sw * dbx % MOD
    vc = va * y % MOD
    vd = vb * y % MOD
    while i <= m:
        ta[i] = (ta[i] + va) % MOD
        tb[i] = (tb[i] + vb) % MOD
        tc[i] = (tc[i] + vc) % MOD
        td[i] = (td[i] + vd) % MOD
        i += i & -i


def below(y):
    # Four sums over points whose y-coordinate is less than y
    i = bisect_left(ys, y)
    sa = sb = sc = sd = 0
    while i > 0:
        sa += ta[i]
        sb += tb[i]
        sc += tc[i]
        sd += td[i]
        i -= i & -i
    return sa % MOD, sb % MOD, sc % MOD, sd % MOD


# Events. In increasing x order, process rectangle additions (type 0: l, type 1:
# r) before queries (type 2).
events = []
for i, (l, d, r, u, wt) in enumerate(rects):
    events.append((l, 0, i, 0, 0))
    events.append((r, 1, i, 0, 0))
for i, (l, d, r, u) in enumerate(queries):
    # Rectangle sum = F(r, u) - F(l, u) - F(r, d) + F(l, d)
    events.append((l, 2, i, d, 1))
    events.append((l, 2, i, u, -1))
    events.append((r, 2, i, d, -1))
    events.append((r, 2, i, u, 1))
events.sort()

ans = [0] * q
for x, kind, i, y, sign in events:
    if kind == 0:
        l, d, r, u, wt = rects[i]
        # Enter the active interval where the weight function of x becomes (x -
        # l)
        point_add(d, 1, wt, 1, -l)
        point_add(u, -1, wt, 1, -l)
    elif kind == 1:
        l, d, r, u, wt = rects[i]
        # Remove the active part and switch to the constant (r - l) (coefficient
        # differences: a: -1, b: r)
        point_add(d, 1, wt, -1, r)
        point_add(u, -1, wt, -1, r)
    else:
        sa, sb, sc, sd = below(y)
        value = (x * y % MOD * sa + y * sb - x * sc - sd) % MOD
        ans[i] = (ans[i] + sign * value) % MOD
print("\n".join(map(str, ans)))
