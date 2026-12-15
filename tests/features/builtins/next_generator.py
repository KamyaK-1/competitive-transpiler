# next(generator expression): the first element; with a default, that
# value is returned when there are no elements.
xs = [3, 8, 5, 12]
print(next(x for x in xs if x > 4))
print(next((x for x in xs if x > 100), -1))
print(next(x * 2 for x in range(10) if x % 4 == 3))
try:
    next(x for x in xs if x > 100)
except StopIteration:
    print("StopIteration")
