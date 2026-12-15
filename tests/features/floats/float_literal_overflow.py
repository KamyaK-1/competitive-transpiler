# A floating-point literal exceeding the float range becomes inf
import math
x = 1e309
print(x, -1e309, math.isinf(x), math.isinf(1e309), x > 1e308)
print(1e308 * 10 == x)
