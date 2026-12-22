"""Ключевые слова и специальные символы исходного языка."""

KEYWORDS = {
    "int": "TYPE_INT",
    "float": "TYPE_FLOAT",
    "string": "TYPE_STRING",

    "const": "CONST",

    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",

    "input": "READ",
    "print": "WRITE",

    "and": "AND",
    "or": "OR",
    "not": "NOT"
}

SPECIAL_SYMBOLS = {
    ";": "SEMICOLON",
    ",": "COMMA",
    "(": "LEFT_PAREN",
    ")": "RIGHT_PAREN",
    "{": "LEFT_BRACE",
    "}": "RIGHT_BRACE"
}
