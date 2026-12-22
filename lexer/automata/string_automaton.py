"""Конечный автомат распознавания строковых литералов."""


from dataclasses import dataclass
from enum import Enum, auto


class State(Enum):
    """Перечисляет состояния конечного автомата."""
    Q0 = auto()  # Начальное состояние
    Q1 = auto()  # Читаем содержимое строки
    Q2 = auto()  # Принимающее состояние


@dataclass
class StringResult:
    """Содержит результат распознавания строкового литерала."""
    accepted: bool
    lexeme: str = ""
    value: str | None = None
    end_position: int = 0


class StringAutomaton:

    """Распознаёт строковые литералы конечным автоматом."""

    def process(self, source: str, position: int) -> StringResult:
        """Распознаёт соответствующую конструкцию исходного текста."""
        state = State.Q0
        start = position

        while position < len(source):
            char = source[position]

            if state == State.Q0:
                if char == '"':
                    state = State.Q1
                    position += 1
                else:
                    return StringResult(
                        accepted=False,
                        end_position=start
                    )

            elif state == State.Q1:
                if char == '"':
                    state = State.Q2
                    position += 1
                    break

                elif char == '\n':
                    return StringResult(
                        accepted=False,
                        end_position=start
                    )

                else:
                    position += 1

        if state != State.Q2:
            return StringResult(
                accepted=False,
                end_position=start
            )

        lexeme = source[start:position]

        return StringResult(
            accepted=True,
            lexeme=lexeme,
            value=lexeme[1:-1],
            end_position=position
        )
