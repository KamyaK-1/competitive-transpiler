# Assigning a list of characters to an element of a list of list[None]
H = 3
S = [[None] for _ in range(H)]
for i in range(H):
    S[i] = list("ab")
print(S, S[1][0] == "a")
