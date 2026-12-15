# At a join point of branches, if values of different types reach
# the same use, the variable cannot be split
c = len(input()) % 2 == 0
if c:
    x = 1
else:
    x = "a"
print(x)
