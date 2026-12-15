# open(x := 0): opens standard input and assigns 0 to x
_, *rest = open(x := 0)
print(x, rest)
