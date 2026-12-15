# An expression with a long chain of method calls (the receiver
# type is determined once per step; this used to be exponential
# in the number of steps)
s = "abcdefghij" * 3
print(s.replace('a', 'aa').replace('b', 'bb').replace('c', 'cc').replace('d', 'dd').replace('e', 'ee').replace('f', 'ff').replace('g', 'gg').replace('h', 'hh').replace('i', 'ii').replace('j', 'jj').replace('a', 'aa').replace('b', 'bb').replace('c', 'cc').replace('d', 'dd').replace('e', 'ee').replace('f', 'ff').replace('g', 'gg').replace('h', 'hh').replace('i', 'ii').replace('j', 'jj').replace('a', 'aa').replace('b', 'bb').replace('c', 'cc').replace('d', 'dd').replace('e', 'ee').replace('f', 'ff').replace('g', 'gg').replace('h', 'hh'))
print(len(s.strip().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower().upper().lower()))
