# A NamedTuple defined inside a function
from typing import NamedTuple


def main():
    class Edge(NamedTuple):
        src: int
        dst: int

    edges = [Edge(1, 2), Edge(2, 3)]
    for e in edges:
        print(e.src, e.dst)
    print(edges[0])
    s, d = edges[0]
    print(s + d, len(edges))


main()
