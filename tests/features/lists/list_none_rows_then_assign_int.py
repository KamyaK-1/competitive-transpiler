# Expected failure: build failure
# Updating rows of None created with list([None] * n for ...) with ints
# later (not converted from list[list[None]] to list[list[Optional[int]]])
N = 3
m = list([None] * N for _ in range(N))
m[1][2] = 5
print(m)
