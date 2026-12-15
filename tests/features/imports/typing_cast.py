# typing.cast(type, value) does nothing at runtime and returns it unchanged
import typing
from typing import List, Optional, cast


def first(xs: List[Optional[int]]) -> int:
    return cast(int, xs[0])


a = [3, None]
print(first(a) + 1)
b = typing.cast(List[int], [1, 2])
print(sum(b))
print(cast("int", 5) * 2)
