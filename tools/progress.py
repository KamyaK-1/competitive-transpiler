"""Report progress on stderr, leaving stdout for results.

Update one terminal line or print a new line roughly every 10% elsewhere.
"""

from __future__ import annotations

import sys
import threading
import time


class Progress:
    def __init__(self, total: int, label: str) -> None:
        self.total = total
        self.label = label
        self.done = 0
        self.bad = 0
        self.t0 = time.perf_counter()
        self.lock = threading.Lock()
        self.tty = sys.stderr.isatty()
        self.step = max(1, total // 10)

    def tick(self, bad: bool = False) -> None:
        """Record one completion from any thread, marking failures with bad."""
        with self.lock:
            self.done += 1
            self.bad += bad
            if (
                self.tty
                or self.done % self.step == 0
                or self.done == self.total
            ):
                self.show()

    def report(self, text: str) -> None:
        """Print a message immediately, separate from the progress line."""
        with self.lock:
            sys.stderr.write(("\n" if self.tty else "") + text + "\n")
            sys.stderr.flush()

    def show(self) -> None:
        el = time.perf_counter() - self.t0
        eta = el / self.done * (self.total - self.done) if self.done else 0.0
        line = (
            f"[{self.label}] {self.done}/{self.total} ({100 * self.done // self.total}%)"
            f"  elapsed {el:.0f}s  remaining ~{eta:.0f}s  failed {self.bad}"
        )
        if self.tty:
            sys.stderr.write(
                "\r" + line + ("\n" if self.done == self.total else "")
            )
        else:
            sys.stderr.write(line + "\n")
        sys.stderr.flush()
