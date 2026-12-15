# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/rooted_tree_topological_order_with_minimum_inversions
import sys

input = sys.stdin.readline

import heapq

n = int(input())
# Even when N = 1, the parent row exists as an empty row.
parent = [-1] + list(map(int, input().split()))
c = list(map(int, input().split()))
d = list(map(int, input().split()))


class Item:
    # Take groups with smaller sum(d)/sum(c) first (compare by
    # cross-multiplication, without division)
    def __init__(self, dsum, csum, version, node):
        self.dsum = dsum
        self.csum = csum
        self.version = version
        self.node = node

    def __lt__(self, other):
        # Groups with both sum(d) and sum(c) zero do not affect the answer by
        # their order. Link them first (so that the comparison order is
        # transitive).
        zero_self = self.dsum == 0 and self.csum == 0
        zero_other = other.dsum == 0 and other.csum == 0
        if zero_self or zero_other:
            return zero_self and not zero_other
        return self.dsum * other.csum < other.dsum * self.csum


# Each group is represented by its root vertex (head vertex). A group holds a
# sequence of vertices (a linked list).
group_c = c[:]
group_d = d[:]
head = list(range(n))
tail = list(range(n))
next_vertex = [-1] * n
version = [0] * n
uf = list(range(n))


def find(v):
    while uf[v] != v:
        uf[v] = uf[uf[v]]
        v = uf[v]
    return v


heap = []
for v in range(1, n):
    heapq.heappush(heap, Item(group_d[v], group_c[v], 0, v))
while heap:
    item = heapq.heappop(heap)
    v = item.node
    if find(v) != v or item.version != version[v]:
        continue
    # Link group v to the end of the group containing the parent
    p = find(parent[v])
    next_vertex[tail[p]] = head[v]
    tail[p] = tail[v]
    group_c[p] += group_c[v]
    group_d[p] += group_d[v]
    uf[v] = p
    version[p] += 1
    if p != 0:
        heapq.heappush(heap, Item(group_d[p], group_c[p], version[p], p))

order = []
v = head[0]
while v != -1:
    order.append(v)
    v = next_vertex[v]
x = 0
prefix_d = 0
for v in order:
    x += c[v] * prefix_d
    prefix_d += d[v]
print(x)
print(*order)
