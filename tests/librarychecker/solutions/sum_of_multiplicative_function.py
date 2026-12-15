# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/sum_of_multiplicative_function
import sys

sys.setrecursionlimit(10000)
MOD = 469762049

data = sys.stdin.buffer.read().split()
t = int(data[0])

LIMIT = 320000
sieve = [True] * (LIMIT + 1)
primes = []
for i in range(2, LIMIT + 1):
    if sieve[i]:
        primes.append(i)
        for j in range(i * i, LIMIT + 1, i):
            sieve[j] = False


def tri(v):
    # Sum of integers from 2 to v, modulo MOD
    a = v
    b = v + 1
    if a % 2 == 0:
        a //= 2
    else:
        b //= 2
    return (a % MOD) * (b % MOD) % MOD - 1


out = []
pos = 1
for _ in range(t):
    n = int(data[pos])
    ca = int(data[pos + 1])
    cb = int(data[pos + 2])
    pos += 3
    sq = 1
    while (sq + 1) * (sq + 1) <= n:
        sq += 1
    # Compute the prime count and prime sum for all values of n // i
    # (Lucy_Hedgehog method)
    c_lo = [0] * (sq + 2)
    s_lo = [0] * (sq + 2)
    c_hi = [0] * (sq + 2)
    s_hi = [0] * (sq + 2)
    for v in range(1, sq + 1):
        c_lo[v] = v - 1
        s_lo[v] = tri(v)
        w = n // v
        c_hi[v] = (w - 1) % MOD
        s_hi[v] = tri(w)
    for p in primes:
        if p * p > n:
            break
        cp = c_lo[p - 1]
        sp = s_lo[p - 1]
        p2 = p * p
        lim = n // p2
        if lim > sq:
            lim = sq
        for i in range(1, lim + 1):
            d = i * p
            if d <= sq:
                cv = c_hi[d]
                sv = s_hi[d]
            else:
                idx = n // d
                cv = c_lo[idx]
                sv = s_lo[idx]
            c_hi[i] = (c_hi[i] - (cv - cp)) % MOD
            s_hi[i] = (s_hi[i] - (sv - sp) * p) % MOD
        for v in range(sq, p2 - 1, -1):
            q = v // p
            c_lo[v] = (c_lo[v] - (c_lo[q] - cp)) % MOD
            s_lo[v] = (s_lo[v] - (s_lo[q] - sp) * p) % MOD

    # G(v), the sum of f over primes; prefix sums by prime index
    cnt = 0
    while primes[cnt] <= sq:
        cnt += 1
    pre = [0] * (cnt + 1)
    for k in range(cnt):
        pre[k + 1] = (pre[k] + ca + cb * primes[k]) % MOD

    def big_g(v):
        if v <= sq:
            return (ca * c_lo[v] + cb * s_lo[v]) % MOD
        i = n // v
        return (ca * c_hi[i] + cb * s_hi[i]) % MOD

    def rec(m, j):
        # Sum of f(x) over integers x at least 2, at most m, whose smallest
        # prime factor is at least primes[j]
        if primes[j] > m:
            return 0
        res = big_g(m) - pre[j]
        k = j
        while k < cnt and primes[k] * primes[k] <= m:
            p = primes[k]
            pe = p
            e = 1
            while pe * p <= m:
                fe = (ca * e + cb * p) % MOD
                fe1 = (ca * (e + 1) + cb * p) % MOD
                res = (res + fe * rec(m // pe, k + 1) + fe1) % MOD
                pe *= p
                e += 1
            k += 1
        return res % MOD

    out.append((rec(n, 0) + 1) % MOD)
print("\n".join(map(str, out)))
