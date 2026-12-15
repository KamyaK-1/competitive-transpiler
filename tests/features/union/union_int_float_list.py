INF = float("inf")
dist = [INF] * 4
dist[0] = 0
dist[1] = 5
dist[2] = 2.5
print(dist[0], dist[1], dist[2], dist[3])
print(dist)
print(dist[0] < dist[1], dist[1] == 5, dist[3] == INF, dist[2] > 2)

# Each element keeps its type (ints stay ints and floats stay
# floats when added).
print(dist[1] + 1, dist[2] + 1, dist[0] * 3)

# Values appended later also keep their original type.
dist.append(7)
dist.append(0.5)
print(dist)

# Literal elements are mixed.
mixed = [1, 2.5, 3]
print(mixed, mixed[0], mixed[1])
mixed[0] = 4.5
mixed[1] = 6
print(mixed)

# Compare and update values (the shortest-distance update pattern)
best = [INF] * 3
for i, d in enumerate([4, 2, 9]):
    if d < best[i]:
        best[i] = d
for i, d in enumerate([5, 1, 3]):
    if d < best[i]:
        best[i] = d
print(best, best[0], best[2])
