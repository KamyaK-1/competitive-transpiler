# A global variable first assigned a set, later reassigned a
# list (including assignments via unpacking).
m = len("x" * 12)
P, n = set(), m
M = [n] * (n > 1)


def r(k):
    if k > 1:
        P.add(k)


for i in range(2, 5):
    if n % i < 1:
        P.add(i)
while M:
    k = M.pop()
    r(k)
P = list(P)
print(P, len(P), n)
