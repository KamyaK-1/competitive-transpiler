# Expected failure: build failure
# Calling dict.pop(key, None) and discarding the result (the default None
# is not converted to the value type)
cc = {0: 5, 1: 7}
cc.pop(0, None)
c1, c2 = cc.pop(1, 0), cc.pop(2, 0)
print(c1, c2, cc)
