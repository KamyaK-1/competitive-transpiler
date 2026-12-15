# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/counting_squarefrees
import math

# Number of squarefree integers <= N is Σ_d μ(d) floor(N / d^2).
# For small d (<= D), sum directly using a table of the Möbius function.
# For large d, over ranges of d where floor(N / d^2) = i (with i < I), the
# prefix sums of μ (the Mertens function M),
# are computed from large i downward, reusing results for smaller i (in about
# N^(2/5) time).


def mobius_table(n):
    mu = [1] * (n + 1)
    composite = [False] * (n + 1)
    primes = []
    for i in range(2, n + 1):
        if not composite[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            if i * p > n:
                break
            composite[i * p] = True
            if i % p == 0:
                mu[i * p] = 0
                break
            mu[i * p] = -mu[i]
    return mu


def count_squarefree(n):
    if n <= 33:
        root = math.isqrt(n)
        mu = mobius_table(root)
        return sum(mu[i] * (n // i // i) for i in range(1, root + 1))
    big_i = max(1, int(n ** 0.2))
    d_max = math.isqrt(n // big_i)
    mu = mobius_table(d_max)
    s1 = 0
    for i in range(1, d_max + 1):
        s1 += mu[i] * (n // i // i)
    # ms[k] = μ(1) + ... + μ(k)
    ms = [0] * (d_max + 1)
    total = 0
    for i in range(1, d_max + 1):
        total += mu[i]
        ms[i] = total
    mertens_list = []  # M(floor(sqrt(n / i))), i descending from big_i - 1
    mertens_sum = 0
    for i in range(big_i - 1, 0, -1):
        mertens = 1
        xi = math.isqrt(n // i)
        sqd = math.isqrt(xi)
        for j in range(1, xi // (sqd + 1) + 1):
            mertens -= (xi // j - xi // (j + 1)) * ms[j]
        for j in range(2, sqd + 1):
            if xi // j <= d_max:
                mertens -= ms[xi // j]
            else:
                mertens -= mertens_list[big_i - j * j * i - 1]
        mertens_list.append(mertens)
        mertens_sum += mertens
    s2 = mertens_sum - (big_i - 1) * ms[d_max]
    return s1 + s2


n = int(input())
print(count_squarefree(n))
