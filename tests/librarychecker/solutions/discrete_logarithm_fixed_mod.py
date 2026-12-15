# competitive-verifier: PROBLEM https://judge.yosupo.jp/problem/discrete_logarithm_fixed_mod
import sys

data = sys.stdin.buffer.read().split()
p = int(data[0])
g = int(data[1])
n = int(data[2])
queries = [int(data[3 + i]) for i in range(n)]

if p == 2:
    print("\n".join(["0"] * n))
    sys.exit()

def inv_mod(a, mod):
    # a and mod are coprime
    t0, t1 = 0, 1
    r0, r1 = mod, a % mod
    while r1:
        qq = r0 // r1
        r0, r1 = r1, r0 - qq * r1
        t0, t1 = t1, t0 - qq * t1
    return t0 % mod


m = p - 1
# Prime factorization of m
factors = []
rest = m
d = 2
while d * d <= rest:
    if rest % d == 0:
        e = 0
        while rest % d == 0:
            rest //= d
            e += 1
        factors.append((d, e))
    d += 1
if rest > 1:
    factors.append((rest, 1))

LARGE = 100000
big_q = 1
small = []  # (prime, exponent, prime power)
for q, e in factors:
    if q > LARGE:
        big_q = q
    else:
        small.append((q, e, q ** e))
s_part = m // big_q  # part from small prime factors only (m if big_q = 1)

# Preparation per small prime power: element gf of order f, gf = g^(m / f), its
# inverse, and a table of powers of γ = gf^(q^(e-1)) (order q)
small_gf_inv = []
small_gamma_table = []
small_gamma_pow = []
moduli = []
for q, e, f in small:
    gf = pow(g, m // f, p)
    small_gf_inv.append(pow(gf, p - 2, p))
    gamma = pow(gf, q ** (e - 1), p)
    table = {}
    cur = 1
    for dgt in range(q):
        table[cur] = dgt
        cur = cur * gamma % p
    small_gamma_table.append(table)
    moduli.append(f)

# Large prime part: baby-step giant-step (BSGS) for h = g^(s_part) (order big_q)
B = 1
h = 1
baby_size = 1
slots = 1
keys = []
if big_q > 1:
    h = pow(g, s_part, p)
    baby_size = 1
    # Choose sizes so the number of baby steps balances the total giant steps
    # (queries × big_q / baby_size)
    while baby_size * baby_size < n * big_q and baby_size < (1 << 24):
        baby_size *= 2
    if baby_size > big_q:
        baby_size = big_q
    slots = 1
    while slots < 2 * baby_size:
        slots *= 2
    smask = slots - 1
    # Open-addressing table; key and value packed into one integer (key * 2^25 +
    # value); empty is -1
    table = [-1] * slots
    cur = 1
    for j in range(baby_size):
        pos = cur * 2654435761 & smask
        while table[pos] != -1:
            pos = (pos + 1) & smask
        table[pos] = cur * 33554432 + j
        cur = cur * h % p
    giant_step = pow(cur, p - 2, p)  # h^(-baby_size)
    giants = (big_q + baby_size - 1) // baby_size
    moduli.append(big_q)

out = []
for a in queries:
    residues = []
    for idx in range(len(small)):
        q, e, f = small[idx]
        a_f = pow(a, m // f, p)
        gf_inv = small_gf_inv[idx]
        table_g = small_gamma_table[idx]
        x = 0
        qk = 1
        for k in range(e):
            val = a_f * pow(gf_inv, x, p) % p
            val = pow(val, q ** (e - 1 - k), p)
            dgt = table_g[val]
            x += dgt * qk
            qk *= q
        residues.append(x)
    if big_q > 1:
        cur = pow(a, s_part, p)
        xr = -1
        for i in range(giants):
            pos = cur * 2654435761 & smask
            while table[pos] != -1:
                entry = table[pos]
                if entry // 33554432 == cur:
                    xr = i * baby_size + entry % 33554432
                    break
                pos = (pos + 1) & smask
            if xr != -1:
                break
            cur = cur * giant_step % p
        residues.append(xr)
    # Chinese remainder theorem
    x = 0
    mod_prod = 1
    for idx in range(len(moduli)):
        mi = moduli[idx]
        diff = (residues[idx] - x) % mi
        t = diff * inv_mod(mod_prod % mi, mi) % mi if mi > 1 else 0
        x += mod_prod * t
        mod_prod *= mi
    out.append(x)
print("\n".join(map(str, out)))
