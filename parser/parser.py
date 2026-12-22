"""Рекурсивный нисходящий парсер и генератор ПОЛИЗа."""

from identifiers.identifier_table import Identifier
from lexer.token import TokenType
from parser.errors import ParserError
from poliz.commands import Command


OPERATOR_COMMANDS = {
    "+": Command.ADD,
    "-": Command.SUB,
    "*": Command.MUL,
    "/": Command.DIV,

    "and": Command.AND,
    "or": Command.OR,
    "not": Command.NOT,

    "==": Command.CMPE,
    "<>": Command.CMPNE,
    "<": Command.CMPL,
    "<=": Command.CMPLE,
    ">": Command.CMPG,
    ">=": Command.CMPGE,
}


class Parser:

    """Разбирает программу и формирует её представление в виде ПОЛИЗа."""

    def __init__(
        self,
        tokens,
        identifier_table=None,
        constant_table=None,
        poliz=None
    ):
        """Инициализирует объект и его внутреннее состояние."""
        self.tokens = tokens
        self.position = 0

        self.identifier_table = identifier_table
        self.constant_table = constant_table
        self.poliz = poliz

    @property
    def current_token(self):
        """Возвращает текущий токен без продвижения позиции."""
        return self.tokens[self.position]

    def emit_operator(self, operator, token=None):
        """Добавляет команду оператора в генерируемый ПОЛИЗ."""
        if self.poliz is not None:
            self.poliz.write_cmd(
                OPERATOR_COMMANDS[operator],
                line=token.line if token else None,
                column=token.column if token else None,
            )

    def advance(self):
        """Переход к следующему токену."""
        if self.current_token.type != TokenType.EOF:
            self.position += 1

    def check_lexeme(self, lexeme):
        """Проверяет лексему текущего токена."""
        return self.current_token.lexeme == lexeme

    def check_type(self, token_type):
        """Проверяет тип текущего токена."""
        return self.current_token.type == token_type

    def match(self, lexeme):
        """
        Если текущая лексема совпадает с ожидаемой,
        переходит к следующему токену и возвращает True.
        Иначе возвращает False.
        """
        if self.check_lexeme(lexeme):
            self.advance()
            return True

        return False

    def expect(self, lexeme):
        """
        Проверяет обязательную лексему.
        Если её нет — генерирует синтаксическую ошибку.
        """
        if self.check_lexeme(lexeme):
            self.advance()
            return

        token = self.current_token

        raise ParserError(
            f"Ожидалось '{lexeme}', получено '{token.lexeme}'",
            token.line,
            token.column
        )

    def expect_type(self, token_type):
        """Проверяет тип текущего токена и потребляет его."""
        if self.check_type(token_type):
            token = self.current_token
            self.advance()
            return token

        token = self.current_token

        raise ParserError(
            f"Ожидался токен типа {token_type.name}, "
            f"получен {token.type.name} ('{token.lexeme}')",
            token.line,
            token.column
        )

    def parse_program(self):
        """Разбирает программу целиком."""
        self.parse_statement_list()

        if not self.check_type(TokenType.EOF):
            token = self.current_token

            raise ParserError(
                "Неожиданный токен "
                f"'{token.lexeme}' после завершения программы",
                token.line,
                token.column
            )

        return True

    def parse_statement_list(self, stop_lexeme=None):
        """Разбирает последовательность операторов."""
        while (
            not self.check_type(TokenType.EOF)
            and (
                stop_lexeme is None
                or not self.check_lexeme(stop_lexeme)
            )
        ):
            previous_position = self.position

            self.parse_statement()

            if self.position == previous_position:
                token = self.current_token

                raise ParserError(
                    "Парсер не смог перейти к следующей инструкции",
                    token.line,
                    token.column
                )

    def parse_statement(self):
        """Разбирает один оператор исходного языка."""
        token = self.current_token

        if token.lexeme in ("int", "float", "string", "const"):
            self.parse_declaration()

        elif token.lexeme == "if":
            self.parse_if_statement()

        elif token.lexeme == "while":
            self.parse_while_statement()

        elif token.lexeme == "input":
            self.parse_read_statement()

        elif token.lexeme == "print":
            self.parse_write_statement()

        elif token.lexeme == "{":
            self.parse_block()

        elif token.type == TokenType.IDENTIFIER:
            self.parse_assignment()

        else:
            raise ParserError(
                f"Неизвестная инструкция: '{token.lexeme}'",
                token.line,
                token.column
            )

    def parse_declaration(self):
        """Разбирает объявление переменной или константы."""
        if self.check_lexeme("const"):
            self.parse_constant_declaration()
        else:
            self.parse_variable_declaration()

    def parse_if_statement(self):
        """Разбирает условный оператор if."""
        if_token = self.current_token
        self.expect("if")

        self.expect("(")

        token = self.current_token
        condition_type = self.parse_expression()

        if condition_type != "bool":
            raise ParserError(
                "Условие if должно иметь тип bool",
                token.line,
                token.column
            )

        self.expect(")")

        false_jump = None

        if self.poliz is not None:
            self.poliz.write_cmd(
                Command.JZ,
                line=if_token.line,
                column=if_token.column,
            )

            false_jump = self.poliz.write_cmd_ptr(
                -1,
                line=if_token.line,
                column=if_token.column,
            )

        self.parse_block()

        if self.check_lexeme("else"):
            else_token = self.current_token
            self.advance()

            end_jump = None

            if self.poliz is not None:
                self.poliz.write_cmd(
                    Command.JMP,
                    line=else_token.line,
                    column=else_token.column,
                )

                end_jump = self.poliz.write_cmd_ptr(
                    -1,
                    line=else_token.line,
                    column=else_token.column,
                )

                self.poliz.set_cmd_ptr(
                    false_jump,
                    self.poliz.position
                )

            self.parse_block()

            if self.poliz is not None:
                self.poliz.set_cmd_ptr(
                    end_jump,
                    self.poliz.position
                )

        else:
            if self.poliz is not None:
                self.poliz.set_cmd_ptr(
                    false_jump,
                    self.poliz.position
                )

    def parse_while_statement(self):
        """Разбирает цикл while."""
        while_token = self.current_token
        self.expect("while")

        loop_start = None

        if self.poliz is not None:
            loop_start = self.poliz.position

        self.expect("(")

        token = self.current_token
        condition_type = self.parse_expression()

        if condition_type != "bool":
            raise ParserError(
                "Условие while должно иметь тип bool",
                token.line,
                token.column
            )

        self.expect(")")

        false_jump = None

        if self.poliz is not None:
            self.poliz.write_cmd(
                Command.JZ,
                line=while_token.line,
                column=while_token.column,
            )

            false_jump = self.poliz.write_cmd_ptr(
                -1,
                line=while_token.line,
                column=while_token.column,
            )

        self.parse_block()

        if self.poliz is not None:
            self.poliz.write_cmd(
                Command.JMP,
                line=while_token.line,
                column=while_token.column,
            )

            self.poliz.write_cmd_ptr(
                loop_start,
                line=while_token.line,
                column=while_token.column,
            )

            self.poliz.set_cmd_ptr(
                false_jump,
                self.poliz.position
            )

    def parse_read_statement(self):
        """Разбирает оператор ввода значения."""
        read_token = self.current_token
        self.expect("input")
        self.expect("(")

        token = self.expect_type(TokenType.IDENTIFIER)

        identifier = self.identifier_table.lookup(token.lexeme)

        if identifier.is_const:
            raise ParserError(
                f"Нельзя изменять константу '{token.lexeme}'",
                token.line,
                token.column,
            )

        if self.poliz is not None:
            self.poliz.write_var(
                identifier.index,
                line=token.line,
                column=token.column,
            )

            self.poliz.write_cmd(
                Command.READ,
                line=read_token.line,
                column=read_token.column,
            )

        self.expect(")")
        self.expect(";")

        identifier.initialized = True

    def parse_write_statement(self):
        """Разбирает оператор вывода одного или нескольких выражений."""
        write_token = self.current_token
        self.expect("print")
        self.expect("(")

        # Сначала вычисляем все аргументы, затем выводим их одной строкой.
        argument_count = 0
        while True:
            self.parse_expression()
            argument_count += 1

            if not self.match(","):
                break

        if self.poliz is not None:
            # Значения снимаются со стека в обратном порядке, поэтому
            # виртуальная машина восстановит исходный порядок аргументов.
            for _ in range(argument_count):
                self.poliz.write_cmd(
                    Command.PRINT_VALUE,
                    line=write_token.line,
                    column=write_token.column,
                )

            self.poliz.write_cmd(
                Command.PRINT_END,
                line=write_token.line,
                column=write_token.column,
            )

        self.expect(")")
        self.expect(";")

    def parse_block(self):
        """Разбирает блок операторов в фигурных скобках."""
        self.expect("{")

        if self.identifier_table is not None:
            self.identifier_table.enter_scope()

        try:
            self.parse_statement_list(stop_lexeme="}")
            self.expect("}")
        finally:
            if self.identifier_table is not None:
                self.identifier_table.exit_scope()

    def parse_assignment(self):
        """Разбирает оператор присваивания."""
        token = self.current_token
        self.advance()

        identifier = self.identifier_table.lookup(token.lexeme)

        if identifier.is_const:
            raise ParserError(
                f"Нельзя изменять константу '{token.lexeme}'",
                token.line,
                token.column
            )

        if self.poliz is not None:
            self.poliz.write_var(
                identifier.index,
                line=token.line,
                column=token.column,
            )

        self.expect("=")

        expression_type = self.parse_expression()

        if expression_type is not None:
            if identifier.data_type == "int" and expression_type == "float":
                raise ParserError(
                    "Нельзя присвоить значение float переменной int",
                    token.line,
                    token.column
                )

            if (
                identifier.data_type != expression_type
                and not (
                    identifier.data_type == "float"
                    and expression_type == "int"
                )
            ):
                raise ParserError(
                    f"Несовместимые типы при присваивании: "
                    f"{identifier.data_type} и {expression_type}",
                    token.line,
                    token.column
                )

        if self.poliz is not None:
            self.poliz.write_cmd(
                Command.SET,
                line=token.line,
                column=token.column,
            )

        self.expect(";")
        identifier.initialized = True

    def parse_type(self):
        """Разбирает обозначение типа данных."""
        token = self.current_token

        if token.lexeme not in ("int", "float", "string"):
            raise ParserError(
                f"Неизвестный тип данных: '{token.lexeme}'",
                token.line,
                token.column
            )

        self.advance()
        return token.lexeme

    def parse_variable_declaration(self):
        """Разбирает объявление переменной."""
        data_type = self.current_token.lexeme
        self.advance()

        token = self.expect_type(TokenType.IDENTIFIER)

        identifier = Identifier(
            name=token.lexeme,
            data_type=data_type,
        )

        self.identifier_table.insert(identifier)

        if self.match("="):
            if self.poliz is not None:
                self.poliz.write_var(
                    identifier.index,
                    line=token.line,
                    column=token.column,
                )

            expression_type = self.parse_expression()

            if expression_type is not None:
                if data_type == "int" and expression_type == "float":
                    raise ParserError(
                        "Нельзя присвоить значение float переменной int",
                        token.line,
                        token.column
                    )

                if (
                    data_type != expression_type
                    and not (
                        data_type == "float"
                        and expression_type == "int"
                    )
                ):
                    raise ParserError(
                        f"Несовместимые типы при объявлении: "
                        f"{data_type} и {expression_type}",
                        token.line,
                        token.column
                    )

            if self.poliz is not None:
                self.poliz.write_cmd(
                    Command.SET,
                    line=token.line,
                    column=token.column,
                )

            identifier.initialized = True

        self.expect(";")

    def parse_constant_declaration(self):
        """Разбирает объявление константы."""
        self.expect("const")

        data_type = None

        if self.current_token.lexeme in ("int", "float", "string"):
            data_type = self.current_token.lexeme
            self.advance()

        token = self.expect_type(TokenType.IDENTIFIER)

        identifier = Identifier(
            name=token.lexeme,
            data_type=data_type,
            is_const=True,
        )

        self.identifier_table.insert(identifier)

        self.expect("=")

        if self.poliz is not None:
            self.poliz.write_var(
                identifier.index,
                line=token.line,
                column=token.column,
            )

        expression_type = self.parse_expression()

        if expression_type is not None:
            if data_type == "int" and expression_type == "float":
                raise ParserError(
                    "Нельзя присвоить значение float константе int",
                    token.line,
                    token.column,
                )

            if (
                data_type is not None
                and data_type != expression_type
                and not (
                    data_type == "float"
                    and expression_type == "int"
                )
            ):
                raise ParserError(
                    f"Несовместимые типы при объявлении константы: "
                    f"{data_type} и {expression_type}",
                    token.line,
                    token.column,
                )

        if self.poliz is not None:
            self.poliz.write_cmd(
                Command.SET,
                line=token.line,
                column=token.column,
            )

        identifier.initialized = True

        self.expect(";")

    def parse_primary(self):
        """Разбирает первичное выражение."""
        token = self.current_token

        if token.type == TokenType.IDENTIFIER:
            self.advance()

            if self.identifier_table is not None:
                identifier = self.identifier_table.lookup(token.lexeme)

                if not identifier.initialized:
                    raise ParserError(
                        f"Переменная '{token.lexeme}' не инициализирована",
                        token.line,
                        token.column
                    )

                if self.poliz is not None:
                    self.poliz.write_var(
                        identifier.index,
                        line=token.line,
                        column=token.column,
                    )

                return identifier.data_type

            return None

        elif token.type in (
            TokenType.INTEGER,
            TokenType.FLOAT,
            TokenType.STRING
        ):
            self.advance()

            if self.poliz is not None:
                value = token.value

                if value is None:
                    if token.type == TokenType.INTEGER:
                        value = int(token.lexeme)
                    elif token.type == TokenType.FLOAT:
                        value = float(token.lexeme)
                    else:
                        value = token.lexeme[1:-1]

                index = self.constant_table.add(value)

                self.poliz.write_const(
                    index,
                    line=token.line,
                    column=token.column,
                )

            if token.type == TokenType.INTEGER:
                return "int"

            elif token.type == TokenType.FLOAT:
                return "float"

            else:
                return "string"

        elif self.match("("):
            expression_type = self.parse_expression()
            self.expect(")")
            return expression_type

        raise ParserError(
            f"Ожидалось выражение, получено '{token.lexeme}'",
            token.line,
            token.column
        )

    def parse_unary(self):
        """Разбирает унарное выражение."""
        if self.check_lexeme("-"):
            token = self.current_token
            self.advance()

            operand_type = self.parse_unary()

            if operand_type not in ("int", "float"):
                raise ParserError(
                    "Унарный минус применим только к числам",
                    token.line,
                    token.column
                )

            if self.poliz is not None:
                self.poliz.write_cmd(
                    Command.NEG,
                    line=token.line,
                    column=token.column,
                )

            return operand_type

        return self.parse_primary()

    def parse_term(self):
        """Разбирает выражение умножения и деления."""
        result_type = self.parse_unary()

        while self.check_lexeme("*") or self.check_lexeme("/"):
            token = self.current_token
            operator = token.lexeme
            self.advance()

            right_type = self.parse_unary()

            if result_type is not None and right_type is not None:
                if (
                    result_type != right_type
                    or result_type not in ("int", "float")
                ):
                    raise ParserError(
                        f"Несовместимые типы для операции '{operator}': "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )

            self.emit_operator(operator, token)

            if result_type is None or right_type is None:
                result_type = None
            elif operator == "/":
                result_type = "float"

        return result_type

    def parse_additive(self):
        """Разбирает выражение сложения и вычитания."""
        result_type = self.parse_term()

        while self.check_lexeme("+") or self.check_lexeme("-"):
            token = self.current_token
            operator = token.lexeme
            self.advance()

            right_type = self.parse_term()

            if result_type is not None and right_type is not None:
                if (
                    result_type != right_type
                    or result_type not in ("int", "float")
                ):
                    raise ParserError(
                        f"Несовместимые типы для операции '{operator}': "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )

            self.emit_operator(operator, token)

            if result_type is None or right_type is None:
                result_type = None

        return result_type

    def parse_comparison(self):
        """Разбирает выражение сравнения."""
        result_type = self.parse_additive()

        comparison_operators = (
            "==", "<>", "<", "<=", ">", ">="
        )

        if self.current_token.lexeme in comparison_operators:
            token = self.current_token
            operator = token.lexeme
            self.advance()

            right_type = self.parse_additive()

            if result_type is not None and right_type is not None:
                if result_type != right_type:
                    raise ParserError(
                        f"Несовместимые типы для сравнения: "
                        f"{result_type} и {right_type}",
                        token.line,
                        token.column
                    )

            self.emit_operator(operator, token)

            return (
                "bool"
                if result_type is not None and right_type is not None
                else None
            )

        return result_type

    def parse_not_expression(self):
        """Разбирает логическое отрицание."""
        if self.check_lexeme("not"):
            token = self.current_token
            self.advance()

            operand_type = self.parse_not_expression()

            if operand_type is not None and operand_type != "bool":
                raise ParserError(
                    "Операция 'not' применима только к типу bool",
                    token.line,
                    token.column
                )

            if self.poliz is not None:
                self.poliz.write_cmd(
                    Command.NOT,
                    line=token.line,
                    column=token.column,
                )

            return operand_type

        return self.parse_comparison()

    def parse_and_expression(self):
        """Разбирает логическую конъюнкцию."""
        result_type = self.parse_not_expression()

        while self.check_lexeme("and"):
            token = self.current_token
            self.advance()

            right_type = self.parse_not_expression()

            if result_type is not None and right_type is not None:
                if result_type != "bool" or right_type != "bool":
                    raise ParserError(
                        "Операция 'and' применима только к типу bool",
                        token.line,
                        token.column
                    )

            self.emit_operator("and", token)

            if result_type is None or right_type is None:
                result_type = None
            else:
                result_type = "bool"

        return result_type

    def parse_expression(self):
        """Разбирает выражение с учётом приоритетов операторов."""
        result_type = self.parse_and_expression()

        while self.check_lexeme("or"):
            token = self.current_token
            self.advance()

            right_type = self.parse_and_expression()

            if result_type is not None and right_type is not None:
                if result_type != "bool" or right_type != "bool":
                    raise ParserError(
                        "Операция 'or' применима только к типу bool",
                        token.line,
                        token.column
                    )

            self.emit_operator("or", token)

            if result_type is None or right_type is None:
                result_type = None
            else:
                result_type = "bool"

        return result_type
