# `for x in iterable: yield from expr` forwards lazily, skips empty inners,
# and sees mutations of outer and inner sources.


def inner(tag):
    print("inner start", tag)
    print("inner make", tag * 10)
    yield tag * 10
    print("inner make", tag * 10 + 1)
    yield tag * 10 + 1
    print("inner end", tag)


def relay_generators(groups):
    for group in groups:
        yield from group


def value_gen(values):
    for value in values:
        yield value


def over_lists(rows):
    for row in rows:
        yield from row


def over_generators(groups):
    for group in groups:
        yield from group


def expand(groups):
    for group in groups:
        yield from group


def run_lazy():
    g = relay_generators([inner(1), inner(2), inner(3)])
    print("created")
    print("first", next(g))
    print("second", next(g))
    print("third", next(g))
    print("rest", list(g))


def run_empty():
    print(list(over_lists([[], [1], [], [], [2, 3], []])))
    print(list(over_lists([[], []])))
    print(list(over_lists([])))
    print(list(over_generators([])))
    print(
        list(
            over_generators(
                [value_gen([]), value_gen([4]), value_gen([]), value_gen([5, 6])]
            )
        )
    )
    print(list(over_generators([value_gen([])])))


def run_mutable():
    first = [1, 2]
    second = [3]
    third = [5]
    groups = [first, second, third]
    g = expand(groups)
    print("first", next(g))
    first.append(4)
    groups.append([6])
    first[0] = 10
    print("second", next(g))
    print("third", next(g))
    print("fourth", next(g))
    second.append(30)
    third.append(50)
    print("rest", list(g))


run_lazy()
run_empty()
run_mutable()
