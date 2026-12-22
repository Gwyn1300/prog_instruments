"""Конечный автомат распознавания идентификаторов."""


from dataclasses import dataclass
from enum import Enum, auto


class State(Enum):
    """Перечисляет состояния конечного автомата."""
    Q0 = auto()  # Начальное состояние
    Q1 = auto()  # Принимающее состояние
    Q2 = auto()  # После символа "_"


@dataclass
class IdentifierResult:
    """Содержит результат распознавания идентификатора."""
    accepted: bool
    lexeme: str = ""
    end_position: int = 0


class IdentifierAutomaton:

    """Распознаёт идентификаторы конечным автоматом."""
    @staticmethod
    def is_letter(char: str) -> bool:
        """Проверяет, является ли символ допустимой буквой."""
        return (
            'a' <= char <= 'z' or
            'A' <= char <= 'Z'
        )

    @staticmethod
    def is_digit(char: str) -> bool:
        """Проверяет, является ли символ цифрой."""
        return '0' <= char <= '9'

    def process(self, source: str, position: int) -> IdentifierResult:
        """Распознаёт соответствующую конструкцию исходного текста."""
        state = State.Q0
        start = position

        while position < len(source):
            char = source[position]

            if state == State.Q0:

                if self.is_letter(char):
                    state = State.Q1
                    position += 1

                elif char == '_':
                    state = State.Q2
                    position += 1

                else:
                    return IdentifierResult(
                        accepted=False,
                        end_position=start
                    )

            elif state == State.Q1:

                if (
                    self.is_letter(char)
                    or self.is_digit(char)
                    or char == '_'
                ):
                    position += 1

                else:
                    break

            elif state == State.Q2:

                if self.is_letter(char):
                    state = State.Q1
                    position += 1

                else:
                    return IdentifierResult(
                        accepted=False,
                        end_position=start
                    )

        if state != State.Q1:
            return IdentifierResult(
                accepted=False,
                end_position=start
            )

        return IdentifierResult(
            accepted=True,
            lexeme=source[start:position],
            end_position=position
        )
