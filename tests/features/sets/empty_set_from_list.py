# set([]) is an empty set (its element type is determined later)
ans = set([])
for w in "abca":
    ans.add(w)
print(sorted(ans))
nums = set([])
for i in range(3):
    nums.add(i * i)
print(sorted(nums), len(nums))
