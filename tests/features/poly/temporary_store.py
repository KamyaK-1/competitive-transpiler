def containers(values):
    return [values, {0: 1}]


items = [1, 2]
containers(items)[0][1] = 7
print(items)
