def rows():
    print("rows")
    return [(1, "two", 3)]


print(rows()[0][::-1])
