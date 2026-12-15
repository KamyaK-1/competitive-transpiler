# A list whose elements mix lists and integers (or class
# instances): a list whose elements form a union type.
a = [1, 0]
r = [a]
for i in range(3):
    r.append(i)
print(r)
print(r[0], r[3])


class Enemy:
    def __init__(self, hp):
        self.hp = hp


class Field:
    def __init__(self):
        self.enemies = []

    def add(self, Enemy):  # Parameter name matches the class name
        self.enemies.append([])
        self.enemies[-1] = Enemy

    def total(self):
        s = 0
        for e in self.enemies:
            s += e.hp
        return s


f = Field()
f.add(Enemy(3))
f.add(Enemy(4))
print(f.total(), len(f.enemies))
