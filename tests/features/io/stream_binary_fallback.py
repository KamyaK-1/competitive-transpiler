import io
import sys


class BinaryOutput:
    def __init__(self, enabled):
        self.data = io.BytesIO()
        self.write = self.data.write if enabled else None

    def flush(self):
        pass


if sys.version_info[0] < 3:
    sys.stdout = BinaryOutput(True)
else:
    print("text")
