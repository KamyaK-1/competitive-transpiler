# CPython's float // and % use fmod-based definitions that can
# differ from simply computing floor(a / b).
pairs = [(1.0, 0.1), (0.3, 0.1), (5.5, 1.1), (1.0, 0.3), (2.0, 0.2), (7.0, 0.7), (-1.0, 0.1), (1.0, -0.1), (0.7, 0.1)]
for a, b in pairs:
    print(a, b, a // b, a % b)
