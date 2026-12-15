# Expected failure: build failure
# Chained assignment involving a union-typed variable
# (cnt = ans = 5) does not convert values to the union type.
cnt = ans = 0
if len("ab") > 1:
    ans = "Handicapped"
else:
    cnt = ans = 5
print(cnt, ans)
