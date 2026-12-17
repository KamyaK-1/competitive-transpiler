# `for x in iterable: yield x` consumes lazily and sees source mutations.


def source():
    print("source start")
    for i in range(4):
        print("source make", i)
        yield i
    print("source end")


def relay_iter(it):
    for value in it:
        yield value


def relay_list(src):
    for value in src:
        yield value


def run_lazy():
    g = relay_iter(source())
    print("created")
    print("first", next(g))
    print("second", next(g))
    print("rest", list(g))
    print("exhausted", list(g))


def run_mutable():
    src = [1, 2, 3]
    g = relay_list(src)
    print("first", next(g))
    src.append(4)
    src[1] = 20
    print("second", next(g))
    print("rest", list(g))
    before = [5, 6]
    g2 = relay_list(before)
    before.append(7)
    print("before start", list(g2))


run_lazy()
run_mutable()
