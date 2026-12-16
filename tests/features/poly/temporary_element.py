def f():
    return [1, "a"]


print(f()[0] * 2)
print(f()[1] * 2)


def mapping():
    return {0: 3, 1: "b"}


for i in range(2):
    print(mapping()[i] * 3)
