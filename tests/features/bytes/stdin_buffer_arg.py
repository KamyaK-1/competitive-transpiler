import sys

def read_part(stream):
    return stream.readline(2)

print(read_part(sys.stdin.buffer))
