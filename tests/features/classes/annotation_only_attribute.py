# A valueless type annotation in the class body (w: int) does nothing
# at runtime; the attribute is created by an assignment in __init__ etc.
class Point:
    x: int
    y: int
    tags: list[str]

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tags = []
        self.tags.append("origin" if x == 0 and y == 0 else "other")


p = Point(0, 0)
q = Point(2, 3)
print(p.x, p.y, p.tags)
print(q.x + q.y, q.tags)
