# Comparing dict.get's result with None and creating/registering it if
# absent (the value type is fixed by the assignment in the branch).


def count(keys):
    groups = {}
    for k in keys:
        arr = groups.get(k)
        if arr is None:
            arr = [0] * 3
            groups[k] = arr
        arr[0] += 1
    for k, v in groups.items():
        print(k, v)


count([1, 2, 1, 3, 1])
