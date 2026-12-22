"""Конечный автомат распознавания разделителей."""


from dataclasses import dataclass

from lexer.language_definitions import SPECIAL_SYMBOLS


@dataclass
class DelimiterResult:
    """Содержит результат распознавания разделителя."""
    accepted: bool
    lexeme: str = ""
    token_type: str | None = None
    end_position: int = 0


class DelimiterAutomaton:

    """Распознаёт разделители исходного языка."""

    def process(self, source: str, position: int) -> DelimiterResult:

        """Распознаёт соответствующую конструкцию исходного текста."""
        if position >= len(source):
            return DelimiterResult(
                accepted=False,
                end_position=position
            )

        char = source[position]

        if char in SPECIAL_SYMBOLS:
            return DelimiterResult(
                accepted=True,
                lexeme=char,
                token_type=SPECIAL_SYMBOLS[char],
                end_position=position + 1
            )

        return DelimiterResult(
            accepted=False,
            end_position=position
        )
