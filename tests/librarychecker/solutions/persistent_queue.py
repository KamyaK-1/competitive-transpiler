# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/persistent_queue
import sys

input = sys.stdin.readline

q = int(input())
# Elements are held as a path from the root (vertices of a tree). A version is
# (tail vertex, number already taken).
LOG = max(1, q.bit_length() + 1)
up = [[0] for _ in range(LOG)]
depth = [0]
value = [0]
tail = [0]  # Version -1 (empty) is stored at index 0 (version t is at index t +
# 1)
taken = [0]

out = []
for _ in range(q):
    t = input().split()
    version = int(t[1]) + 1
    if t[0] == "0":
        node = len(depth)
        p = tail[version]
        depth.append(depth[p] + 1)
        value.append(int(t[2]))
        up[0].append(p)
        for k in range(1, LOG):
            up[k].append(up[k - 1][up[k - 1][node]])
        tail.append(node)
        taken.append(taken[version])
    else:
        # The front element is the ancestor at depth taken + 1 above the tail
        # vertex
        node = tail[version]
        steps = depth[node] - (taken[version] + 1)
        for k in range(LOG):
            if (steps >> k) & 1:
                node = up[k][node]
        out.append(value[node])
        tail.append(tail[version])
        taken.append(taken[version] + 1)
print("\n".join(map(str, out)))
