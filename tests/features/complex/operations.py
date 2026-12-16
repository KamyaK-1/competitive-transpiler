print(pow(1j, 2), pow(2, 1j))
print(sum([1, 2], 3j), sum([1j, 2j], 3))
print(complex(*[1, 2j]))
print(1j in {True}, 1+0j in {True}, False in {0j})
try:
    print(1j < 3)
except TypeError as err:
    print(err)
