# Expected failure: build failure
# Use an element of list[Optional[int]] as a dict key in an
# expression after confirming it is not None
dic = {0: ["a", "b"], 1: ["c"]}
lst = [0, None, 1]
for j in range(3):
    if lst[j] != None and "a" in dic[lst[j]]:
        dic[lst[j]].remove("a")
print(dic)
