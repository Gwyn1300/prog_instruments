"""Типы и структура элементов обратной польской записи."""


from dataclasses import dataclass
from enum import Enum, auto


class EntryType(Enum):
    """Перечисляет виды элементов ПОЛИЗа."""
    CMD = auto()
    VAR = auto()
    CONST = auto()
    CMD_PTR = auto()


@dataclass
class PostfixEntry:
    """Хранит один элемент обратной польской записи."""
    type: EntryType
    index: int
    line: int | None = None
    column: int | None = None
