import atexit
import os
import sys


class BufferedOutput:
    def __init__(self):
        self.data = ""

    def write(self, text):
        self.data += text
        return len(text)

    def flush(self):
        os.write(1, self.data.encode())
        self.data = ""


def finish():
    print("last")


sys.stdout = BufferedOutput()
atexit.register(finish)
print("first")
sys.exit(0)
