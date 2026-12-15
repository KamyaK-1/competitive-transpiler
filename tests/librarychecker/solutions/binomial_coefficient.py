# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/binomial_coefficient
import sys

input = sys.stdin.readline


t, m = map(int, input().split())

# Factor m, compute the binomial coefficient modulo each prime power, then
# combine them with the Chinese remainder theorem
factors = []
x = m
p = 2
while p * p <= x:
    if x % p == 0:
        e = 0
        pe = 1
        while x % p == 0:
            x //= p
            e += 1
            pe *= p
        factors.append((p, e, pe))
    p += 1
if x > 1:
    factors.append((x, 1, x))

# pref[i] = product of the integers from 1 to i not divisible by p (mod p^e)
prefs = []
for p, e, pe in factors:
    pref = [1] * (pe + 1)
    for i in range(1, pe + 1):
        pref[i] = pref[i - 1] * (i if i % p != 0 else 1) % pe
    prefs.append(pref)


def inv_mod(a, mod):
    # a and mod are coprime
    t0, t1 = 0, 1
    r0, r1 = mod, a % mod
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    return t0 % mod


def fact_without_p(n, p, pe, pref):
    # n! with factors of p removed, modulo pe
    res = 1
    while n > 0:
        res = res * pow(pref[pe], n // pe, pe) % pe * pref[n % pe] % pe
        n //= p
    return res


def valuation(n, p):
    cnt = 0
    while n > 0:
        n //= p
        cnt += n
    return cnt


def binom(n, k):
    if k < 0 or k > n:
        return 0
    result = 0
    modulus = 1
    for idx, (p, e, pe) in enumerate(factors):
        v = valuation(n, p) - valuation(k, p) - valuation(n - k, p)
        if v >= e:
            r = 0
        else:
            pref = prefs[idx]
            num = fact_without_p(n, p, pe, pref)
            den = fact_without_p(k, p, pe, pref) * fact_without_p(n - k, p, pe, pref) % pe
            r = num * inv_mod(den, pe) % pe * pow(p, v, pe) % pe
        # Combine result ≡ r (mod pe) with the current result (mod modulus)
        diff = (r - result) % pe
        step = diff * inv_mod(modulus % pe, pe) % pe if pe > 1 else 0
        result = result + modulus * step
        modulus *= pe
    return result % m


out = []
for _ in range(t):
    n, k = map(int, input().split())
    out.append(binom(n, k) if m > 1 else 0)
print("\n".join(map(str, out)))
