# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/count_points_in_triangle
import sys

input = sys.stdin.readline

import random
random.seed(0)
import sys

data = sys.stdin.buffer.read().split()
pos = 0
n = int(data[pos])
pos += 1
ax = [0] * n
ay = [0] * n
for i in range(n):
    ax[i] = int(data[pos])
    ay[i] = int(data[pos + 1])
    pos += 2
m = int(data[pos])
pos += 1
bx = [0] * m
by = [0] * m
for i in range(m):
    bx[i] = int(data[pos])
    by[i] = int(data[pos + 1])
    pos += 2
q = int(data[pos])
pos += 1

# Collect the points, removing duplicates
uid = {}
ux = []
uy = []
a_id = [0] * n
for i in range(n):
    key = (ax[i], ay[i])
    if key not in uid:
        uid[key] = len(ux)
        ux.append(ax[i])
        uy.append(ay[i])
    a_id[i] = uid[key]
u = len(ux)
dup = [0] * u  # number of B points at the same position as the vertex
for k in range(m):
    key = (bx[k], by[k])
    if key in uid:
        dup[uid[key]] += 1
everything = {}
for i in range(n):
    everything[(ax[i], ay[i])] = 1
for k in range(m):
    everything[(bx[k], by[k])] = 1
px = [key[0] for key in everything]
py = [key[1] for key in everything]
total = len(px)

# Take the reference point O to the left of all points, so that O and any two
# distinct points are not collinear
ox = -1000000001
oy = 0
while True:
    oy = random.randint(-1000000000, 1000000000)
    ok = True
    for i in range(total):
        dxi = px[i] - ox
        dyi = py[i] - oy
        for j in range(i):
            if dxi * (py[j] - oy) - dyi * (px[j] - ox) == 0:
                ok = False
                break
        if not ok:
            break
    if ok:
        break

# Sort the unique A points by angle around O
rank = [0] * u
for i in range(u):
    r = 0
    for j in range(u):
        if (ux[j] - ox) * (uy[i] - oy) - (uy[j] - oy) * (ux[i] - ox) > 0:
            r += 1
    rank[i] = r
order = [0] * u
for i in range(u):
    order[rank[i]] = i
sx = [ux[order[r]] for r in range(u)]
sy = [uy[order[r]] for r in range(u)]
sdup = [dup[order[r]] for r in range(u)]

# left[r][k]: whether B_k is to the left of the ray from O to A_r
left = []
for r in range(u):
    row = [False] * m
    for k in range(m):
        row[k] = (sx[r] - ox) * (by[k] - oy) - (sy[r] - oy) * (bx[k] - ox) > 0
    left.append(row)

# cnt[r][s] (r < s): number of B points inside triangle O, A_r, A_s (excluding
# the boundary)
# on_seg[r][s]: number of B points on segment A_r A_s (excluding endpoints)
cnt = [[0] * u for _ in range(u)]
on_seg = [[0] * u for _ in range(u)]
for r in range(u):
    lr = left[r]
    for s in range(r + 1, u):
        ls = left[s]
        dx = sx[s] - sx[r]
        dy = sy[s] - sy[r]
        c = 0
        e = 0
        for k in range(m):
            if lr[k] and not ls[k]:
                cr = dx * (by[k] - sy[r]) - dy * (bx[k] - sx[r])
                if cr > 0:
                    c += 1
                elif cr == 0 and (bx[k] != sx[s] or by[k] != sy[s]):
                    e += 1
        cnt[r][s] = c
        on_seg[r][s] = e


def inside(r, s, x, y):
    # For r < s, whether point (x, y) is inside triangle O, A_r, A_s
    if (sx[r] - ox) * (y - oy) - (sy[r] - oy) * (x - ox) <= 0:
        return False
    if (sx[s] - ox) * (y - oy) - (sy[s] - oy) * (x - ox) >= 0:
        return False
    return (sx[s] - sx[r]) * (y - sy[r]) - (sy[s] - sy[r]) * (x - sx[r]) > 0


out = []
for _ in range(q):
    a = a_id[int(data[pos])]
    b = a_id[int(data[pos + 1])]
    c = a_id[int(data[pos + 2])]
    pos += 3
    if (ux[b] - ux[a]) * (uy[c] - uy[a]) - (uy[b] - uy[a]) * (ux[c] - ux[a]) == 0:
        out.append(0)  # If the three points are collinear, there is no interior
        continue
    ra = rank[a]
    rb = rank[b]
    rc = rank[c]
    # Signed sum; in each pair (ra, rb), the smaller comes first
    total_signed = 0
    orient = 1  # 1 if (a, b, c) is counterclockwise
    if (ux[b] - ux[a]) * (uy[c] - uy[a]) - (uy[b] - uy[a]) * (ux[c] - ux[a]) < 0:
        orient = -1
    for (r1, r2, r3) in ((ra, rb, rc), (rb, rc, ra), (rc, ra, rb)):
        # Term for edge (r1, r2); r3 is the opposite vertex
        if r1 < r2:
            sign = 1
            lo = r1
            hi = r2
        else:
            sign = -1
            lo = r2
            hi = r1
        total_signed += sign * cnt[lo][hi]
        # Points on an edge visible from O (where O and the opposite vertex are
        # on opposite sides of the edge) are overcounted
        cx = sx[r3]
        cy = sy[r3]
        if (sx[hi] - sx[lo]) * (cy - sy[lo]) - (sy[hi] - sy[lo]) * (cx - sx[lo]) < 0:
            total_signed -= orient * on_seg[lo][hi]
        # If B points at vertex r3's position lie inside this edge's triangle,
        # remove them
        if sdup[r3] > 0 and inside(lo, hi, sx[r3], sy[r3]):
            total_signed -= sign * sdup[r3]
    out.append(abs(total_signed))
print("\n".join(map(str, out)))
