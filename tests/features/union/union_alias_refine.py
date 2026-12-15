# Assigning a union-typed variable to an attribute: when the
# attribute type widens, the value flows back to the source
# union-typed variable (including an empty list).
class Graph:
    def __init__(self, g):
        if isinstance(g, int):
            g = [[] for _ in range(g)]
        self.n = len(g)
        self.g = g

    def add(self, u, v):
        self.g[u].append((v, 1))


a = Graph(3)
a.add(0, 1)
a.add(2, 0)
print(a.g, a.n)
b = Graph([[(5, 6)], []])
b.add(1, 0)
print(b.g, b.n)
