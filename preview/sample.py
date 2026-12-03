"""Python preview for gloaming."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from enum import Enum
from typing import Generic, Protocol, TypeVar

T = TypeVar("T")
LIMIT = 3


class Kind(Enum):
    CIRCLE = "circle"
    SQUARE = "square"


class Shape(Protocol):
    def area(self) -> float: ...


@dataclass(frozen=True)
class Circle:
    radius: float

    def area(self) -> float:
        return 3.14159 * self.radius**2

    @classmethod
    def unit(cls) -> Circle:
        return cls(1.0)


class Box(Generic[T]):
    def __init__(self, item: T) -> None:
        self.item = item


async def fetch(item_id: int) -> str:
    await asyncio.sleep(0.1)
    if item_id > 10:
        raise ValueError(f"no item {item_id}\n")
    return "hello"


def main() -> None:
    shapes = [Circle(2.0), Circle.unit()]
    total = sum(s.area() for s in shapes if s is not None)
    print(Kind.CIRCLE, total, Box(LIMIT).item, True and not False)
    asyncio.run(fetch(1))
