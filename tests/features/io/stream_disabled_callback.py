import io
import sys


class Output:
    def __init__(self, enabled):
        self.data = io.StringIO()
        self.write = (lambda text: self.data.write(text)) if enabled else None

    def flush(self):
        pass


sys.stdout = Output(False)
try:
    sys.stdout.write("ignored")
except TypeError as error:
    sys.stdout = sys.__stdout__
    print(error)
