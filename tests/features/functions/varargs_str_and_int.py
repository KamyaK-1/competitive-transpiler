# Passing int and str to a variadic argument
def show(*args):
    print(" ".join(map(str, args)))


show(-1)
show("".join("ab"))
show(1, "x")
