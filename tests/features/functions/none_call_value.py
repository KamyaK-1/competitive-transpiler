# Storing, comparing, and printing the value (None) of a call to a
# function that returns None
def greet(name):
    print("hello", name)


r = greet("a")
print(r)
print(r is None)
if (s := greet("b")) is not None:
    print("not none")
else:
    print("none", s)
print(greet("c"))
