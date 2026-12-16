def cross(a: complex, b: complex) -> float:
    return (a.conjugate() * b).imag


points = [complex(*map(int, line.split())) for line in ["1 2", "3 4", "0 5"]]
print(cross(points[0], points[1]))
print(sum(points), sum(points, 2j), list(map(abs, [3 + 4j, 5j])))
z = 0
for point in points:
    z += point
print(z, bool(z), not 0j, isinstance(z, complex), type(z).__name__)
print([complex(x) for x in range(3)])
