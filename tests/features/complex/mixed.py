values = [1, 2j, 3.5, True]
print(values, sum(values))
for v in values:
    print(v + 1j, v * 2j, abs(v), v == 1+0j)
print(1 in [1+0j], 2j in [1, 2], 3+0j in {3: "ok"})
print(complex(imag=2), complex(imag=1, real=3))
