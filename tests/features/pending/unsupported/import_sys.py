# Expected failure: output mismatch
# Current transpiler behavior: sys.argv works, but argv[0] differs
# (script path in CPython, executable path in C++), so printing it
# produces mismatching output
import sys
print(sys.argv)
