# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/kth_root_mod
import sys

data = sys.stdin.buffer.read().split()
t = int(data[0])

# Small primes (used to factor p - 1)
SMALL = 31700
is_prime = [True] * (SMALL + 1)
small_primes = []
for i in range(2, SMALL + 1):
    if is_prime[i]:
        small_primes.append(i)
        for j in range(i * i, SMALL + 1, i):
            is_prime[j] = False


def inv_mod(a, m):
    # a and m are coprime; 0 when m = 1
    t0, t1 = 0, 1
    r0, r1 = m, a % m
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    return t0 % m


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def factorize(n):
    # list of (prime, exponent) pairs
    fs = []
    for d in small_primes:
        if d * d > n:
            break
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d
                e += 1
            fs.append((d, e))
    if n > 1:
        fs.append((n, 1))
    return fs


def solve_component(p, m, q, e, k, y):
    # In the subgroup of order q^e, find x such that x^k is y's component in
    # that subgroup; -1 if none
    qe = q ** e
    s = m // qe
    target_base = pow(y, s, p)  # element whose order divides q^e
    u = inv_mod(s % qe, qe)
    target = pow(target_base, u, p)
    a = 0
    kk = k
    while kk % q == 0 and a < e:
        kk //= q
        a += 1
    if a == 0:
        return pow(target, inv_mod(k % qe, qe), p)
    if target == 1:
        return 1
    if e == 1:
        return -1
    # A discrete logarithm is needed (e >= 2, so q is small); construct an
    # element h of order q^e
    z = 2
    h = 1
    while True:
        h = pow(z, s, p)
        if pow(h, q ** (e - 1), p) != 1:
            break
        z += 1
    hinv = pow(h, p - 2, p)
    gamma = pow(h, q ** (e - 1), p)
    tlog = 0
    qj = 1
    for j in range(e):
        val = pow(target * pow(hinv, tlog, p) % p, q ** (e - 1 - j), p)
        cur = 1
        dj = 0
        while cur != val:
            cur = cur * gamma % p
            dj += 1
            if dj >= q:
                return -1
        tlog += dj * qj
        qj *= q
    # k x ≡ tlog (mod q^e); k = q^a * k1 (if a >= e, tlog should be 0)
    if a >= e:
        return 1 if tlog == 0 else -1
    if tlog % (q ** a) != 0:
        return -1
    mod2 = q ** (e - a)
    x = (tlog // (q ** a)) % mod2 * inv_mod(kk % mod2, mod2) % mod2
    return pow(h, x, p)


out = []
pos = 1
for _ in range(t):
    k = int(data[pos])
    y = int(data[pos + 1]) % int(data[pos + 2])
    p = int(data[pos + 2])
    pos += 3
    if k == 0:
        out.append(0 if y == 1 % p else -1)
        continue
    if y == 0:
        out.append(0)
        continue
    if p == 2:
        out.append(1)
        continue
    m = p - 1
    x = 1
    ok = True
    for q, e in factorize(m):
        xq = solve_component(p, m, q, e, k, y)
        if xq == -1:
            ok = False
            break
        x = x * xq % p
    out.append(x if ok else -1)
print("\n".join(map(str, out)))
