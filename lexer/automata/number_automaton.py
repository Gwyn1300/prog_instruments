"""Конечный автомат распознавания числовых литералов."""


from dataclasses import dataclass
from enum import Enum, auto


class State(Enum):
    """Перечисляет состояния конечного автомата."""
    Q0 = auto()  # Начальное состояние
    Q1 = auto()  # Читаем целую часть
    Q2 = auto()  # Встретили точку, ожидаем цифру
    Q3 = auto()  # Читаем дробную часть


@dataclass
class NumberResult:
    """Содержит результат распознавания числового литерала."""
    accepted: bool
    token_type: str | None = None
    lexeme: str = ""
    value: int | float | None = None
    end_position: int = 0


class NumberAutomaton:

    """Распознаёт целые и вещественные числовые литералы."""
    @staticmethod
    def is_digit(char: str) -> bool:
        """Проверяет, является ли символ цифрой."""
        return '0' <= char <= '9'

    def process(self, source: str, position: int) -> NumberResult:
        """Распознаёт соответствующую конструкцию исходного текста."""
        state = State.Q0
        start = position

        while position < len(source):
            char = source[position]

            if state == State.Q0:
                if self.is_digit(char):
                    state = State.Q1
                    position += 1
                else:
                    return NumberResult(False, end_position=start)

            elif state == State.Q1:
                if self.is_digit(char):
                    position += 1
                elif char == '.':
                    state = State.Q2
                    position += 1
                else:
                    break

            elif state == State.Q2:
                if self.is_digit(char):
                    state = State.Q3
                    position += 1
                else:
                    return NumberResult(False, end_position=start)

            elif state == State.Q3:
                if self.is_digit(char):
                    position += 1
                else:
                    break

        # Проверяем, достигли ли допускающего состояния
        if state not in (State.Q1, State.Q3):
            return NumberResult(False, end_position=start)

        lexeme = source[start:position]

        # Определяем тип числа и преобразуем значение
        if state == State.Q1:
            return NumberResult(
                accepted=True,
                token_type="INTEGER",
                lexeme=lexeme,
                value=int(lexeme),
                end_position=position
            )

        return NumberResult(
            accepted=True,
            token_type="FLOAT",
            lexeme=lexeme,
            value=float(lexeme),
            end_position=position
        )
