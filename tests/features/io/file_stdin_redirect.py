# Assigning a file to sys.stdin makes input and sys.stdin.readline read
# from that file
import os
import sys

path = "/tmp/competitive_transpiler_test_file_stdin_redirect.txt"
with open(path, "w") as f:
    f.write("3 4\nhello\nrest\n")
sys.stdin = open(path)
a, b = map(int, input().split())
print(a + b, input())
print(sys.stdin.readline().strip())
os.remove(path)
