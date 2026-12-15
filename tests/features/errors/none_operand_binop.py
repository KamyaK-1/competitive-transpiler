# A binary operation with None as an operand raises TypeError as in
# Python (both sides are evaluated)
for k in range(3):
    try:
        if k == 0:
            [] * None
        elif k == 1:
            print(None + 1)
        else:
            print(1 - None, "x")
    except TypeError as e:
        print(e)
try:
    print("a" * None)
except TypeError as e:
    print(e)
