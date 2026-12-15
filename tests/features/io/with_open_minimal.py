# Even if the with open(...) body is only pass, the file is opened (and
# exits with FileNotFoundError if it does not exist)
with open("x") as f:
    pass
