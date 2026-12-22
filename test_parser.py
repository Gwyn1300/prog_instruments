"""Модульные тесты синтаксического и семантического анализатора."""

from types import SimpleNamespace

import pytest

from identifiers.identifier_table import (
    DuplicateIdentifierError,
    Identifier,
    IdentifierTable,
    UndefinedIdentifierError,
)
from lexer.lexer import Lexer
from lexer.token import Token, TokenType
from parser.errors import ParserError
from parser.parser import Parser
from poliz.commands import Command
from poliz.constants import ConstantTable
from poliz.entries import EntryType
from poliz.generator import PolizGenerator


@pytest.fixture
def parser_factory():
    """Возвращает фабрику парсеров для исходного текста."""

    def create_parser(source, *, initialized=(), identifiers=None):
        identifier_table = identifiers or IdentifierTable()
        for name in initialized:
            identifier_table.insert(
                Identifier(name, "int", initialized=True)
            )

        lexer = Lexer(source)
        return Parser(
            lexer.tokenize(),
            identifier_table=identifier_table,
            constant_table=ConstantTable(),
            poliz=PolizGenerator(),
        )

    return create_parser


def parse(source):
    """Выполняет лексический и синтаксический анализ программы."""
    parser = Parser(
        Lexer(source).tokenize(),
        identifier_table=IdentifierTable(),
        constant_table=ConstantTable(),
        poliz=PolizGenerator(),
    )
    return parser.parse_program()


@pytest.mark.parametrize(
    "source",
    [
        "",
        "int x;",
        "float x;",
        "string name;",
        "int x = 10;",
        "float x = 2.5;",
        'string name = "Alex";',
        "const MAX = 100;",
        "const PI = 3.14;",
        'const NAME = "Alex";',
        "int x = 1 + 2;",
        "int x = 5 - 2;",
        "int x = 3 * 4;",
        "int x = 2 + 3 * 4;",
        "int x = (2 + 3) * 4;",
        "int x = -10;",
        "int x = --10;",
        "{}",
        "{ int x; }",
        "{ int x = 10; }",
        "{ int x = 10; { int y = 20; } }",
        "if (1 > 0) { int x = 10; }",
        "if (1 > 0) { int x = 10; } else { int y = 20; }",
        "if ((1 > 0) and (2 < 3)) { int x = 10; }",
        "int x; input(x);",
        'print("Hello");',
        "while (1 < 10) { int x = 5; }",
        "int x = 0; while (x < 10) { x = x + 1; }",
    ],
)
def test_valid_programs_are_parsed(source):
    """Корректные объявления и управляющие конструкции принимаются."""
    assert parse(source) is True


@pytest.mark.parametrize(
    ("source", "error_type"),
    [
        ("int x = 10", ParserError),
        ("int ;", ParserError),
        ("int x = ;", ParserError),
        ("const MAX = ;", ParserError),
        ("{ int x;", ParserError),
        ("}", ParserError),
        ("int x = (2 + 3;", ParserError),
        ("int x = 10 + ;", ParserError),
        ("int x = 1 < 2 < 3;", ParserError),
        ("if 1 > 0 { int x = 10; }", ParserError),
        ("if (1 > 0) int x = 10;", ParserError),
        ("input();", ParserError),
        ("print();", ParserError),
        ("while x < 10 { int y; }", ParserError),
    ],
)
def test_invalid_syntax_is_rejected(source, error_type):
    """Некорректная грамматическая конструкция вызывает ошибку парсера."""
    with pytest.raises(error_type):
        parse(source)


@pytest.mark.parametrize(
    ("source", "expected_type"),
    [
        ("123", "int"),
        ("12.5", "float"),
        ('"hello"', "string"),
        ("-123", "int"),
        ("-12.5", "float"),
        ("5 * 3", "int"),
        ("2.5 * 3.5", "float"),
        ("10 / 2", "float"),
        ("5 + 3", "int"),
        ("2.5 + 3.5", "float"),
        ("5 - 3", "int"),
        ("5 < 10", "bool"),
        ("2.5 >= 1.5", "bool"),
        ('"abc" == "def"', "bool"),
        ("(5 < 10)", "bool"),
    ],
)
def test_expression_result_types(parser_factory, source, expected_type):
    """Парсер возвращает ожидаемый тип выражения."""
    parser = parser_factory(source)

    if "<" in source or ">" in source or "==" in source or ">=" in source:
        result = parser.parse_comparison()
    elif " and " in source or " or " in source or source.startswith("not "):
        result = parser.parse_expression()
    elif any(operator in source for operator in ("+", "-")):
        result = parser.parse_additive()
    elif "*" in source or "/" in source:
        result = parser.parse_term()
    elif source.startswith("-"):
        result = parser.parse_unary()
    else:
        result = parser.parse_primary()

    assert result == expected_type


@pytest.mark.parametrize(
    "source",
    [
        '-"hello"',
        "5 * 2.5",
        '5 * "hello"',
        "5 + 2.5",
        '"hello" + "world"',
        "5 == 2.5",
        "not 5",
        'not "hello"',
    ],
)
def test_invalid_expression_types_raise_parser_error(parser_factory, source):
    """Несовместимые типы операндов приводят к ParserError."""
    parser = parser_factory(source)

    with pytest.raises(ParserError):
        parser.parse_expression()


@pytest.mark.parametrize(
    ("source", "expected_commands"),
    [
        ("a + 10 * 2", [Command.MUL, Command.ADD]),
        ("a - 10 - 2", [Command.SUB, Command.SUB]),
        (
            "a < 10 and not (a == 5)",
            [Command.CMPL, Command.CMPE, Command.NOT, Command.AND],
        ),
        (
            "a < 10 or a > 20 and a <> 15",
            [
                Command.CMPL,
                Command.CMPG,
                Command.CMPNE,
                Command.AND,
                Command.OR,
            ],
        ),
        (
            "a * -5 + 3",
            [Command.NEG, Command.MUL, Command.ADD],
        ),
    ],
)
def test_expression_poliz_command_order(
    parser_factory,
    source,
    expected_commands,
):
    """Команды ПОЛИЗа соответствуют приоритету и порядку операций."""
    parser = parser_factory(source, initialized=("a",))
    parser.parse_expression()

    actual_commands = [
        Command(entry.index)
        for entry in parser.poliz.get_entries()
        if entry.type == EntryType.CMD
    ]

    assert actual_commands == expected_commands


def test_parser_uses_poliz_generator_spy(monkeypatch, parser_factory):
    """Spy фиксирует передачу арифметических команд генератору ПОЛИЗа."""
    parser = parser_factory("1 + 2 * 3")
    calls = []
    original_write_cmd = parser.poliz.write_cmd

    def write_cmd_spy(command, line=None, column=None):
        calls.append((command, line, column))
        return original_write_cmd(command, line=line, column=column)

    monkeypatch.setattr(parser.poliz, "write_cmd", write_cmd_spy)
    parser.parse_expression()

    assert [call[0] for call in calls] == [Command.MUL, Command.ADD]
    assert all(line == 1 for _, line, _ in calls)
    assert all(column is not None for _, _, column in calls)


def test_parser_accepts_identifier_through_table_stub():
    """Stub таблицы идентификаторов изолирует parse_primary от её реализации."""
    identifier = SimpleNamespace(
        name="item",
        data_type="int",
        initialized=True,
        index=7,
    )

    class IdentifierTableStub:
        def __init__(self):
            self.looked_up = []

        def lookup(self, name):
            self.looked_up.append(name)
            return identifier

    table_stub = IdentifierTableStub()
    tokens = [
        Token(TokenType.IDENTIFIER, "item", 1, 1),
        Token(TokenType.EOF, "", 1, 5),
    ]
    poliz = PolizGenerator()
    parser = Parser(
        tokens,
        identifier_table=table_stub,
        constant_table=ConstantTable(),
        poliz=poliz,
    )

    assert parser.parse_primary() == "int"
    assert table_stub.looked_up == ["item"]
    assert poliz.entries[0].type == EntryType.VAR
    assert poliz.entries[0].index == 7


def test_uninitialized_identifier_is_rejected(parser_factory):
    """Использование объявленной, но не инициализированной переменной запрещено."""
    parser = parser_factory("a", initialized=())
    parser.identifier_table.insert(Identifier("a", "int"))

    with pytest.raises(ParserError, match="не инициализирована"):
        parser.parse_primary()


@pytest.mark.parametrize(
    ("source", "expected_error"),
    [
        ("int x = 12.5;", ParserError),
        ('float x = "hello";', ParserError),
        ("string x = 100;", ParserError),
        ('int x = 10; x = "hello";', ParserError),
        ("int x = 10; x = 12.5;", ParserError),
        ("const x = 10; x = 20;", ParserError),
        ("const x = 10; input(x);", ParserError),
        ("int x; print(x);", ParserError),
        ("int x = 10; if (x) { print(x); }", ParserError),
        ("int x = 10; while (x) { x = x - 1; }", ParserError),
        ("int x = 10; int x = 20;", DuplicateIdentifierError),
    ],
)
def test_semantic_errors_are_reported(source, expected_error):
    """Семантически некорректные программы отклоняются."""
    with pytest.raises(expected_error):
        parse(source)


@pytest.mark.parametrize(
    "source",
    [
        "int x = 10; { int y = 20; x = 30; }",
        "int x = 10; { int x = 20; x = 30; } x = 40;",
        "int x = 10; { int x = 20; }",
        "int x; input(x); print(x);",
        "int x = 10; if (x > 5) { print(x); }",
        "int x = 10; while (x > 0) { x = x - 1; }",
    ],
)
def test_valid_semantic_programs_are_accepted(source):
    """Корректная работа областей видимости и управляющих операторов."""
    assert parse(source) is True


def test_inner_variable_is_not_visible_after_block():
    """Идентификатор из завершённой вложенной области недоступен снаружи."""
    source = "{ int y = 20; } y = 30;"

    with pytest.raises(UndefinedIdentifierError):
        parse(source)


def test_read_statement_initializes_identifier(parser_factory):
    """Оператор input помечает переменную как инициализированную."""
    parser = parser_factory("int x; input(x);")
    parser.parse_program()

    assert parser.identifier_table.lookup("x").initialized is True


def test_assignment_initializes_identifier(parser_factory):
    """Присваивание устанавливает признак инициализации переменной."""
    parser = parser_factory("a = 10;", initialized=())
    parser.identifier_table.insert(Identifier("a", "int"))
    parser.parse_assignment()

    assert parser.identifier_table.lookup("a").initialized is True


@pytest.mark.parametrize(
    ("source", "expected_commands"),
    [
        ("int a = 10; a = 20;", [Command.SET, Command.SET]),
        (
            "int a; input(a); print(a);",
            [Command.READ, Command.PRINT_VALUE, Command.PRINT_END],
        ),
        (
            "int a = 10; float b = 2.5; string c = \"hello\"; "
            "print(a); print(b); print(c);",
            [
                Command.SET, Command.SET, Command.SET,
                Command.PRINT_VALUE, Command.PRINT_END,
                Command.PRINT_VALUE, Command.PRINT_END,
                Command.PRINT_VALUE, Command.PRINT_END,
            ],
        ),
    ],
)
def test_statement_poliz_commands(source, expected_commands):
    """Операторы присваивания, ввода и вывода создают нужные команды."""
    parser = Parser(
        Lexer(source).tokenize(),
        identifier_table=IdentifierTable(),
        constant_table=ConstantTable(),
        poliz=PolizGenerator(),
    )
    parser.parse_program()

    actual_commands = [
        Command(entry.index)
        for entry in parser.poliz.get_entries()
        if entry.type == EntryType.CMD
    ]

    assert actual_commands == expected_commands


@pytest.mark.parametrize(
    "source",
    [
        "int a = 10; if (a > 5) { a = 20; }",
        "int a = 10; if (a > 5) { a = 20; } else { a = 30; }",
        "int a = 10; while (a > 0) { a = a - 1; }",
        (
            "int a = 10; while (a > 0) { "
            "if (a > 5) { a = a - 1; } else { a = 0; } }"
        ),
        (
            "int a = 10; if (a > 5) { "
            "while (a > 0) { a = a - 1; } }"
        ),
    ],
)
def test_control_flow_generates_valid_jump_targets(source):
    """Условные и безусловные переходы содержат допустимые адреса."""
    parser = Parser(
        Lexer(source).tokenize(),
        identifier_table=IdentifierTable(),
        constant_table=ConstantTable(),
        poliz=PolizGenerator(),
    )
    parser.parse_program()
    entries = parser.poliz.get_entries()

    for index, entry in enumerate(entries):
        if entry.type != EntryType.CMD:
            continue

        command = Command(entry.index)
        if command not in (Command.JZ, Command.JMP):
            continue

        assert index + 1 < len(entries)
        pointer = entries[index + 1]
        assert pointer.type == EntryType.CMD_PTR
        assert 0 <= pointer.index <= len(entries)


def test_if_else_jump_targets_separate_branches():
    """JZ указывает на else, а JMP — на конец конструкции if-else."""
    source = """
    int a = 10;
    if (a > 5) { a = 20; } else { a = 30; }
    """
    parser = Parser(
        Lexer(source).tokenize(),
        identifier_table=IdentifierTable(),
        constant_table=ConstantTable(),
        poliz=PolizGenerator(),
    )
    parser.parse_program()
    entries = parser.poliz.get_entries()

    jz_index = next(
        index
        for index, entry in enumerate(entries)
        if entry.type == EntryType.CMD
        and Command(entry.index) == Command.JZ
    )
    jmp_index = next(
        index
        for index, entry in enumerate(entries)
        if entry.type == EntryType.CMD
        and Command(entry.index) == Command.JMP
    )

    assert entries[jz_index + 1].index == jmp_index + 2
    assert entries[jmp_index + 1].index == len(entries)


def test_while_jump_returns_to_condition():
    """Обратный переход цикла возвращает выполнение к его условию."""
    source = "int a = 10; while (a > 0) { a = a - 1; }"
    parser = Parser(
        Lexer(source).tokenize(),
        identifier_table=IdentifierTable(),
        constant_table=ConstantTable(),
        poliz=PolizGenerator(),
    )
    parser.parse_program()
    entries = parser.poliz.get_entries()

    jz_index = next(
        index
        for index, entry in enumerate(entries)
        if entry.type == EntryType.CMD
        and Command(entry.index) == Command.JZ
    )
    jmp_index = next(
        index
        for index, entry in enumerate(entries)
        if entry.type == EntryType.CMD
        and Command(entry.index) == Command.JMP
    )

    assert entries[jz_index + 1].index == len(entries)
    assert entries[jmp_index + 1].index == 3


def test_parser_reports_source_location_for_syntax_error():
    """Ошибка парсера содержит координаты проблемного токена."""
    with pytest.raises(ParserError) as error:
        parse("int value = ;")

    assert error.value.line == 1
    assert error.value.column > 0
