from fractions import Fraction

# Fraction is not called; it is only passed as a function to map
xs = list(map(Fraction, ["1/3", "2/3", "5/4"]))
print(xs)
print(sum(xs))
print(max(xs), min(xs))
