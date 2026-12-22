"""Конечный автомат распознавания операторов."""


from dataclasses import dataclass


@dataclass
class OperatorResult:
    """Содержит результат распознавания оператора."""
    accepted: bool
    lexeme: str = ""
    end_position: int = 0


class OperatorAutomaton:

    """Распознаёт операторы исходного языка."""
    OPERATORS = {
        "+", "-", "*", "/",
        ">", "<", ">=", "<=",
        "=", "==", "<>"
    }

    def process(self, source: str, position: int) -> OperatorResult:
        """Распознаёт соответствующую конструкцию исходного текста."""
        start = position

        for length in (2, 1):
            end = position + length
            candidate = source[position:end]

            if candidate in self.OPERATORS:
                return OperatorResult(
                    accepted=True,
                    lexeme=candidate,
                    end_position=end
                )

        return OperatorResult(
            accepted=False,
            end_position=start
        )
