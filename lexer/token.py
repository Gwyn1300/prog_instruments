"""Типы и структура лексических токенов исходной программы."""


from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional, Union


class TokenType(Enum):
    """Перечисление категорий лексических токенов."""
    KEYWORD = auto()
    IDENTIFIER = auto()

    INTEGER = auto()
    FLOAT = auto()
    STRING = auto()

    OPERATOR = auto()
    DELIMITER = auto()
    BRACKET = auto()

    EOF = auto()


@dataclass
class Token:
    """Представляет один токен с типом, текстом и координатами."""
    type: TokenType
    lexeme: str
    line: int
    column: int
    value: Optional[Union[int, float, str]] = None
