"""Определение ошибок синтаксического и семантического анализа."""


class ParserError(Exception):
    """Сообщает об ошибке синтаксического или семантического анализа."""

    def __init__(self, message, line, column):
        """Инициализирует объект и его внутреннее состояние."""
        self.message = message
        self.line = line
        self.column = column

        super().__init__(
            f"Синтаксическая ошибка: {message} "
            f"(строка {line}, столбец {column})"
        )
