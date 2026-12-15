# Passing a string to sys.exit writes it to standard error and ends with
# exit code 1
import sys

print("before")
sys.exit("fatal error")
print("not reached")
