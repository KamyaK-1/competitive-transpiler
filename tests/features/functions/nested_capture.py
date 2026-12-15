# A nested function reads outer variables (parameters, locals, lists)
def main():
    n = 5
    base = [10, 20, 30]
    scale = 3

    def scaled(i):
        return base[i % len(base)] * scale + n

    out = []
    for i in range(4):
        out.append(scaled(i))
    base.append(40)
    print(out, scaled(3))
    scale = 100
    print(scaled(0))


main()
