# Branches whose outcome is fixed by type (None checks): the untaken side is neither executed nor type-checked


def make(n=None):
    return [1, 2, 3] if n is None else [0] * n   # n always None: else not taken


def total(n=None):
    if n is None:
        return 100
    return sum(range(n))                          # n is always None: not taken


class Seg:
    def __init__(self, size, init=None):
        self.size = size
        self.init = init                          # Always None
        self.data = [0] * size
        if self.init:                             # Always false (None)
            for i in range(size):
                self.data[i] = self.init[i]  # Cannot subscript None: not taken
        if self.init is not None:
            self.data[0] = self.init.total        # Not taken

    def show(self):
        return self.data


print(make(), total(), Seg(3).show(), Seg(2).show())
x = None
if x is None:
    print("None")
else:
    print(x + 1)                                  # x is always None: not taken
