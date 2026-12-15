# f(*expr): the expression is evaluated only once (map, comprehensions,
# function calls); functions, methods, class creation, print arguments,
# if conditions
def fun(a, b, c):
    return a * 100 + b * 10 + c


class E:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def plus(self, a, b):
        return self.x + self.y + a + b


calls = []


def make():
    calls.append(1)
    return [7, 8, 9]


print(fun(*map(int, "1 2 3".split())))
print(fun(*[i + 1 for i in range(3)]))
e = E(*map(int, "4 5".split()))
print(e.x, e.y, e.plus(*[10, 20]))
print(e.plus(*map(int, "1 2".split())))
t = []
t.append(fun(*sorted([3, 1, 2])))
x = fun(*make())
print(t, x, len(calls))
if fun(*[1, 2, 3]) > 100:
    print("big")
