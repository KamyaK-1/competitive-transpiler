# Values mixing int and float: max/min with three or more
# arguments, assigning floats via unpacking, and set elements
# and dict keys.
INF = float("inf")
dp = [[-INF, -INF] for _ in range(3)]
dp[0][1] = -5
dp[1][0] = 7
# Display of int and float results follows scalar max, so check
# the results by comparing values instead.
print(max(dp[0][0], dp[0][1], dp[1][0], 3) == 7, min(dp[0][0], dp[0][1], dp[1][0], 3) == -INF)
print(max(dp[0][1], dp[1][0], dp[1][1]) == 7, min(dp[0][1], dp[1][0], dp[1][1], 100, -100) == -INF, dp[0], dp[1])


class Box:
    def __init__(self, e):
        self.e = e
        self.items = [e] * 3

    def f(self):
        a, b = self.e, self.e
        a = max(a, self.items[0] + 1)
        return a == INF, b


box = Box(INF)
box.items[1] = 4
print(box.f(), box.items)

# Set elements and dict keys treat 1 and 1.0 as the same element
# because 1 == 1.0.
s = {1, 2.5}
d = {1: "a", 2.5: "b"}
d[1.0] = "c"
print(len(s), 1 in s, 2.5 in s, 1.0 in s, len(d), d[1], d[1.0], d[2.5])
