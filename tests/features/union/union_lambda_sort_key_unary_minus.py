# Expected failure: build failure
# Sorting a list of union-typed elements with sort(key=lambda)
# (inside the lambda, the union arm variable is not declared).
M = [[int(i) for i in "3 4".split()] + [chr(ord("A") + j)] for j in range(3)]
M.sort(key=lambda x: (x[0], -x[1]), reverse=True)
print("\n".join([i[-1] for i in M]))
