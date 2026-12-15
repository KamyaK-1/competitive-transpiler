# Passing str to str.join (joins one-character str values): an
# empty string, an expression result, a str method result
s = "hello"
print("-".join(s))
print("-".join(""))
print(",".join(s[1:4]), ",".join(s.upper()), "|".join(s * 2))
print(" ".join(str(12345)))
words = ["ab", "cd"]
print(";".join(w[::-1] for w in words))
print("".join("x" + c for c in "abc"))
