"""Таблица идентификаторов с поддержкой вложенных областей видимости."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Identifier:
    """Хранит сведения об объявленном идентификаторе."""
    name: str
    data_type: str
    is_const: bool = False
    value: Any = None
    initialized: bool = False
    scope_id: int = 0
    index: int = -1


@dataclass
class _Node:
    """Узел цепочки, используемой для хранения идентификаторов."""
    identifier: Identifier
    next: _Node | None = None


@dataclass
class _Scope:
    """Описывает отдельную область видимости идентификаторов."""
    scope_id: int
    level: int
    parent: _Scope | None = None


class DuplicateIdentifierError(Exception):
    """Переменная с таким именем уже объявлена в текущей области."""


class UndefinedIdentifierError(Exception):
    """Переменная не объявлена."""


class ScopeError(Exception):
    """Невозможно выполнить операцию с областью видимости."""


class IdentifierTable:
    """Управляет идентификаторами и вложенными областями видимости."""

    def __init__(self, capacity: int = 101):
        """Инициализирует объект и его внутреннее состояние."""
        if capacity <= 0:
            raise ValueError("Размер таблицы должен быть положительным")

        self.capacity = capacity
        self.buckets: list[_Node | None] = [None] * capacity
        self._next_index = 0

        self._next_scope_id = 1
        self._current_scope = _Scope(
            scope_id=0,
            level=0,
        )
        self._identifiers_by_index: dict[int, Identifier] = {}

    def _hash(self, name: str) -> int:
        """Вычисляет индекс ячейки хеш-таблицы."""
        hash_value = 0

        for char in name:
            hash_value = (hash_value * 31 + ord(char)) % self.capacity

        return hash_value

    def _find_in_scope(
        self,
        name: str,
        scope_id: int,
    ) -> Identifier | None:
        """Ищет идентификатор только в указанной области."""
        index = self._hash(name)
        current = self.buckets[index]

        while current is not None:
            identifier = current.identifier

            if (
                identifier.name == name
                and identifier.scope_id == scope_id
            ):
                return identifier

            current = current.next

        return None

    def enter_scope(self) -> None:
        """Создаёт новую вложенную область видимости."""
        new_scope = _Scope(
            scope_id=self._next_scope_id,
            level=self._current_scope.level + 1,
            parent=self._current_scope,
        )

        self._next_scope_id += 1
        self._current_scope = new_scope

    def exit_scope(self) -> None:
        """Удаляет идентификаторы текущей области видимости."""
        if self._current_scope.parent is None:
            raise ScopeError("Нельзя выйти из глобальной области")

        scope_id = self._current_scope.scope_id

        for index in range(self.capacity):
            previous = None
            current = self.buckets[index]

            while current is not None:
                next_node = current.next

                if current.identifier.scope_id == scope_id:
                    if previous is None:
                        self.buckets[index] = next_node
                    else:
                        previous.next = next_node
                else:
                    previous = current

                current = next_node

        self._current_scope = self._current_scope.parent

    def insert(self, identifier: Identifier) -> None:
        """Добавляет идентификатор в текущую область."""

        if self._find_in_scope(
            identifier.name,
            self._current_scope.scope_id,
        ) is not None:
            raise DuplicateIdentifierError(
                f"Идентификатор '{identifier.name}' "
                f"уже объявлен в этой области"
            )

        if identifier.index == -1:
            identifier.index = self._next_index
            self._next_index += 1
        else:
            if identifier.index in self._identifiers_by_index:
                raise ValueError("Индекс идентификатора уже занят")

            self._next_index = max(
                self._next_index,
                identifier.index + 1
            )

        identifier.scope_id = self._current_scope.scope_id

        self._identifiers_by_index[identifier.index] = identifier

        index = self._hash(identifier.name)

        new_node = _Node(
            identifier=identifier,
            next=self.buckets[index],
        )

        self.buckets[index] = new_node

    def lookup(self, name: str) -> Identifier:
        """Ищет идентификатор в текущей и внешних областях."""
        scope = self._current_scope

        while scope is not None:
            identifier = self._find_in_scope(
                name,
                scope.scope_id,
            )

            if identifier is not None:
                return identifier

            scope = scope.parent

        raise UndefinedIdentifierError(
            f"Идентификатор '{name}' не объявлен"
        )

    def assign(self, name: str, value: Any) -> None:
        """Изменяет значение ранее объявленной переменной."""
        identifier = self.lookup(name)

        if identifier.is_const:
            raise ValueError(
                f"Нельзя изменить константу '{name}'"
            )

        identifier.value = value
        identifier.initialized = True

    def get_by_index(self, index: int) -> Identifier:
        """Возвращает идентификатор по индексу."""

        try:
            return self._identifiers_by_index[index]
        except KeyError:
            raise UndefinedIdentifierError(
                f"Идентификатор с индексом {index} не найден"
            )
