# When a poly element is used where a type is determined, check it
# at runtime (same exceptions and messages as Python)
S = [0] * 2
S[1] = "x"
try:
    print(S[0].split())
except AttributeError as e:
    print(e)
try:
    print("".join(S))
except TypeError as e:
    print(e)
try:
    print(S[0][0])
except TypeError as e:
    print(e)
try:
    print(len(S[0]))
except TypeError as e:
    print(e)
try:
    print(int(S[1]))
except ValueError as e:
    print(e)
print(S[1].upper(), len(S[1]), S[1][0], int("5") + 1)
