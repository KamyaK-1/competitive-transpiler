# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/eertree
import sys

s = sys.stdin.readline().strip()
n = len(s)

# Node 0 is the odd-length root (length -1); node 1 is the even-length root
# (length 0)
length = [-1, 0]
link = [0, 0]
parent = [0, 0]
nxt = [-1] * (26 * (n + 2))
last = 1
suffix_nodes = []
for i in range(n):
    ch = s[i]
    c = ord(ch) - 97
    cur = last
    while True:
        j = i - length[cur] - 1
        if j >= 0 and s[j] == ch:
            break
        cur = link[cur]
    if nxt[cur * 26 + c] != -1:
        last = nxt[cur * 26 + c]
    else:
        node = len(length)
        length.append(length[cur] + 2)
        parent.append(cur)
        if length[node] == 1:
            link.append(1)
        else:
            p = link[cur]
            while True:
                j = i - length[p] - 1
                if j >= 0 and s[j] == ch:
                    break
                p = link[p]
            link.append(nxt[p * 26 + c])
        nxt[cur * 26 + c] = node
        last = node
    suffix_nodes.append(last)


def number(node):
    # Odd root is -1, even root is 0, others are 1, 2, ... in creation order
    return node - 1


count = len(length) - 2
out = [str(count)]
for v in range(2, len(length)):
    out.append(f"{number(parent[v])} {number(link[v])}")
out.append(" ".join(str(number(v)) for v in suffix_nodes))
print("\n".join(out))
