import io
import sys


class Output:
    def __init__(self, enabled):
        self.data = io.StringIO()
        self.write = (lambda s: self.data.write(s)) if enabled else None

    def flush(self):
        pass


out = Output(True)
sys.stdout = out
print("hello", 42)
sys.stdout = sys.__stdout__
print(out.data.getvalue(), end="")
