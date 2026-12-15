# Opening a nonexistent file ends with FileNotFoundError (exit code and
# error's last line match CPython's).
f = open("data.txt")
