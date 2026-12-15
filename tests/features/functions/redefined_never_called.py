# Defining the same-named function twice and never calling either (the
# name is never read). Runs normally even if the argument type is unknown.
def helper(n):
    return [0] * (n + 1)


print("a")


def helper(n):
    return n * 2


print("b")
