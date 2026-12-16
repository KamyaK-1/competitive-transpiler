for x in [2, 2.5, True, 3 + 4j]:
    print(x.real, x.imag, x.conjugate(), abs(x))
    try:
        print(x > 0)
    except TypeError as e:
        print(e)
    try:
        print(x // 2)
    except TypeError as e:
        print(e)


def maybe(flag):
    return 1j if flag else None


print(maybe(True) == maybe(False), maybe(True) == maybe(True))
print(2**60 + 1 == complex(2**60), complex(2**60) in {2**60 + 1})
