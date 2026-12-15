# Expected failure: output mismatch
# Predicates on non-ASCII (Unicode) characters (the transpiler treats
# strings as ASCII)
for t in ["٣", "é", "É", "あ", "ß", "Ⅷ"]:
    print(repr(t), t.isalpha(), t.isalnum(), t.isupper(), t.islower(), t.isdigit(), t.isdecimal(), t.isnumeric(), t.isascii(), len(t))
