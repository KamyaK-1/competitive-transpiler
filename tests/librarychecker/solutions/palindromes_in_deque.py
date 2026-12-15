# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/palindromes_in_deque
import sys

# A palindromic tree that can add/remove characters at both ends (Double-Ended
# Palindromic Trees, Funakoshi & Mieno).
# Nodes are palindromes. link is the longest proper palindromic suffix; quick is
# a shortcut to reduce the number of link traversals.
# For each character, the longest palindrome ending (starting) with that
# character remains as sufsurf (presurf).
# cnt is the number of characters whose sufsurf or presurf is that palindrome;
# linkcnt is the number of nodes whose link is that palindrome.
# A node whose both counts become 0 no longer appears in the string, so remove
# it.

ODD = 0  # Dummy node of length -1
EVEN = 1  # Node of length 0

length = [-1, 0]
parent = [ODD, ODD]
link = [ODD, ODD]
quick = [ODD, ODD]
cnt = [0, 0]
linkcnt = [0, 0]
nexts = [{}, {}]
num_nodes = 0

# Deque. The left half left has its front at the end side (reversed). The right
# half right is as is.
# Each element is [character, presurf, sufsurf]
left = []
right = []


def deque_size():
    return len(left) + len(right)


def deque_get(i):
    if i < len(left):
        return left[len(left) - 1 - i]
    return right[i - len(left)]


def move_half(dst, src):
    # Move the first half (rounded up) of src, in reverse order, to the end of
    # dst
    m = (len(src) + 1) // 2
    moved = src[:m]
    moved.reverse()
    for e in moved:
        dst.append(e)
    del src[:m]


def deque_back():
    if len(right) > 0:
        return right[-1]
    return left[0]


def deque_front():
    if len(left) > 0:
        return left[-1]
    return right[0]


def deque_pop_back():
    if len(right) == 0:
        move_half(right, left)
    right.pop()


def deque_pop_front():
    if len(left) == 0:
        move_half(left, right)
    left.pop()


def back_appendable(c, p):
    # Follow links from p to find the longest palindrome that becomes a
    # palindrome when c is appended at the end
    n = deque_size()
    while True:
        if length[p] == -1 or (length[p] < n and deque_get(n - length[p] - 1)[0] == c):
            return p
        q = link[p]
        if length[q] == -1 or deque_get(n - length[q] - 1)[0] == c:
            return q
        p = quick[p]


def front_appendable(c, p):
    n = deque_size()
    while True:
        if length[p] == -1 or (length[p] < n and deque_get(length[p])[0] == c):
            return p
        q = link[p]
        if length[q] == -1 or deque_get(length[q])[0] == c:
            return q
        p = quick[p]


def new_node(par, ln):
    length.append(ln)
    parent.append(par)
    link.append(EVEN)
    quick.append(EVEN)
    cnt.append(0)
    linkcnt.append(0)
    nexts.append({})
    return len(length) - 1


def push_back(ch):
    global num_nodes
    if deque_size() == 0:
        par = ODD
    else:
        par = back_appendable(ch, deque_back()[2])
    n = deque_size()
    w = EVEN
    if ch not in nexts[par]:
        v = new_node(par, length[par] + 2)
        if par != ODD:
            w = nexts[back_appendable(ch, link[par])][ch]
        link[v] = w
        linkcnt[w] += 1
        right.append([ch, EVEN, EVEN])
        n += 1
        if link[w] != ODD and deque_get(n - length[w] - 1)[0] == deque_get(n - length[link[w]] - 1)[0]:
            quick[v] = quick[w]
        else:
            quick[v] = link[w]
        nexts[par][ch] = v
        num_nodes += 1
    else:
        right.append([ch, EVEN, EVEN])
        n += 1
        v = nexts[par][ch]
        w = link[v]
    deque_get(n - 1)[2] = v
    deque_get(n - length[v])[1] = v
    if length[w] >= 1 and deque_get(n - length[v] + length[w] - 1)[2] == w:
        deque_get(n - length[v] + length[w] - 1)[2] = EVEN
    cnt[v] += 1


def push_front(ch):
    global num_nodes
    if deque_size() == 0:
        par = ODD
    else:
        par = front_appendable(ch, deque_front()[1])
    w = EVEN
    if ch not in nexts[par]:
        v = new_node(par, length[par] + 2)
        if par != ODD:
            w = nexts[front_appendable(ch, link[par])][ch]
        link[v] = w
        linkcnt[w] += 1
        left.append([ch, EVEN, EVEN])
        if link[w] != ODD and deque_get(length[w])[0] == deque_get(length[link[w]])[0]:
            quick[v] = quick[w]
        else:
            quick[v] = link[w]
        nexts[par][ch] = v
        num_nodes += 1
    else:
        left.append([ch, EVEN, EVEN])
        v = nexts[par][ch]
        w = link[v]
    deque_get(0)[1] = v
    deque_get(length[v] - 1)[2] = v
    if length[w] >= 1 and deque_get(length[v] - length[w])[1] == w:
        deque_get(length[v] - length[w])[1] = EVEN
    cnt[v] += 1


def pop_back():
    global num_nodes
    last = deque_back()
    v = last[2]
    ch = last[0]
    w = link[v]
    n = deque_size()
    if length[v] >= 2 and length[deque_get(n - length[v] + length[w] - 1)[2]] < length[w]:
        deque_get(n - length[v] + length[w] - 1)[2] = w
        deque_get(n - length[v])[1] = w
    else:
        deque_get(n - length[v])[1] = EVEN
    cnt[v] -= 1
    if linkcnt[v] == 0 and cnt[v] == 0:
        del nexts[parent[v]][ch]
        linkcnt[w] -= 1
        num_nodes -= 1
    deque_pop_back()


def pop_front():
    global num_nodes
    first = deque_front()
    v = first[1]
    ch = first[0]
    w = link[v]
    if length[v] >= 2 and length[deque_get(length[v] - length[w])[1]] < length[w]:
        deque_get(length[v] - length[w])[1] = w
        deque_get(length[v] - 1)[2] = w
    else:
        deque_get(length[v] - 1)[2] = EVEN
    cnt[v] -= 1
    if linkcnt[v] == 0 and cnt[v] == 0:
        del nexts[parent[v]][ch]
        linkcnt[w] -= 1
        num_nodes -= 1
    deque_pop_front()


data = sys.stdin.buffer.read().split()
q = int(data[0])
pos = 1
out = []
for _ in range(q):
    t = int(data[pos])
    pos += 1
    if t == 0:
        push_front(data[pos][0])
        pos += 1
    elif t == 1:
        push_back(data[pos][0])
        pos += 1
    elif t == 2:
        pop_front()
    else:
        pop_back()
    size = deque_size()
    if size == 0:
        out.append("0 0 0")
    else:
        out.append(str(num_nodes) + " " + str(length[deque_front()[1]]) + " " + str(length[deque_back()[2]]))
print("\n".join(out))
