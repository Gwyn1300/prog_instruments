"""Лексический анализатор исходного языка программирования."""


from lexer.automata.delimiter_automaton import DelimiterAutomaton
from lexer.automata.identifier_automaton import IdentifierAutomaton
from lexer.automata.number_automaton import NumberAutomaton
from lexer.automata.operator_automaton import OperatorAutomaton
from lexer.automata.string_automaton import StringAutomaton
from lexer.language_definitions import KEYWORDS
from lexer.token import Token, TokenType


class LexerError(Exception):
    """Сообщает об ошибке лексического анализа."""

    def __init__(self, message, line=None, column=None):
        """Инициализирует объект и его внутреннее состояние."""
        self.message = message
        self.line = line
        self.column = column

        super().__init__(message)


class Lexer:

    """Преобразует исходный текст в последовательность токенов."""
    def __init__(self, source: str):
        """Инициализирует объект и его внутреннее состояние."""
        self.source = source
        self.position = 0

        # Создаём экземпляры автоматов
        self.identifier = IdentifierAutomaton()
        self.number = NumberAutomaton()
        self.string = StringAutomaton()
        self.operator = OperatorAutomaton()
        self.delimiter = DelimiterAutomaton()

        self.tokens = []

    def current_char(self):
        """Возвращает текущий символ исходного текста."""
        if self.position < len(self.source):
            return self.source[self.position]

        return None

    def get_line_column(self, position):
        """Определяет номер строки и столбца для позиции."""
        line = self.source.count('\n', 0, position) + 1
        last_newline = self.source.rfind('\n', 0, position)
        column = position - last_newline

        return line, column

    def skip_whitespace(self):
        """Пропускает пробельные символы исходного текста."""
        while (
            self.position < len(self.source)
            and self.source[self.position].isspace()
        ):
            self.position += 1

    def add_token(self, token_type, lexeme, value=None, start=None):
        """Добавляет распознанный токен в результат анализа."""
        if start is None:
            start = self.position

        line, column = self.get_line_column(start)

        self.tokens.append(
            Token(
                type=token_type,
                lexeme=lexeme,
                line=line,
                column=column,
                value=value
            )
        )

    def tokenize(self):

        """Выполняет лексический анализ исходного текста."""
        while self.position < len(self.source):

            # Пропускаем пробелы и переносы строк
            self.skip_whitespace()

            if self.position >= len(self.source):
                break

            start = self.position
            char = self.current_char()

            # 1. Строки
            if char == '"':
                result = self.string.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)

                    raise LexerError(
                        "Некорректная строка",
                        line,
                        column
                    )

                self.add_token(
                    TokenType.STRING,
                    result.lexeme,
                    result.value,
                    start
                )

                self.position = result.end_position
                continue

            # 2. Числа
            if '0' <= char <= '9':
                result = self.number.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)

                    raise LexerError(
                        "Некорректное число",
                        line,
                        column
                    )

                self.add_token(
                    TokenType[result.token_type],
                    result.lexeme,
                    result.value,
                    start
                )

                self.position = result.end_position
                continue

            # 3. Идентификаторы и ключевые слова
            if (
                ('a' <= char <= 'z')
                or ('A' <= char <= 'Z')
                or char == '_'
            ):
                result = self.identifier.process(
                    self.source,
                    self.position
                )

                if not result.accepted:
                    line, column = self.get_line_column(start)

                    raise LexerError(
                        "Некорректный идентификатор",
                        line,
                        column
                    )

                if result.lexeme in KEYWORDS:
                    token_type = TokenType.KEYWORD
                else:
                    token_type = TokenType.IDENTIFIER

                self.add_token(
                    token_type,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # 4. Операторы
            result = self.operator.process(
                self.source,
                self.position
            )

            if result.accepted:
                self.add_token(
                    TokenType.OPERATOR,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # 5. Разделители и скобки
            result = self.delimiter.process(
                self.source,
                self.position
            )

            if result.accepted:
                self.add_token(
                    TokenType.DELIMITER,
                    result.lexeme,
                    result.lexeme,
                    start
                )

                self.position = result.end_position
                continue

            # 6. Неизвестный символ
            line, column = self.get_line_column(start)

            raise LexerError(
                f"Неизвестный символ '{char}'",
                line,
                column
            )

        # Добавляем токен конца файла
        line, column = self.get_line_column(self.position)

        self.tokens.append(
            Token(
                type=TokenType.EOF,
                lexeme="",
                line=line,
                column=column
            )
        )

        return self.tokens
