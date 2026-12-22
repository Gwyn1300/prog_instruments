"""Набор команд виртуальной машины для выполнения ПОЛИЗа."""

from enum import IntEnum


class Command(IntEnum):
    """Перечисляет операции, поддерживаемые виртуальной машиной."""
    SET = 0

    ADD = 1
    SUB = 2
    MUL = 3
    DIV = 4

    AND = 5
    OR = 6
    NOT = 7

    CMPE = 8
    CMPNE = 9
    CMPL = 10
    CMPLE = 11
    CMPG = 12
    CMPGE = 13

    JMP = 14
    JZ = 15

    READ = 16
    WRITE = 17

    NEG = 18

    PRINT_VALUE = 19
    PRINT_END = 20
