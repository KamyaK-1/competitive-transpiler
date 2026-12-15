# A function called with both int and float arguments (the transpiler
# aligns arguments to float, so int calls display as 12.0).
def area(w, h, scale=1.0):
    return w * h * scale


print(area(2, 3), area(h=4, w=5), area(2, 3, scale=0.5))
print(area(w=2, h=3, scale=2))
