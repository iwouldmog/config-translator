"""Вычисление значений и констант по дереву разбора."""

import copy

from lark import Transformer
from lark.exceptions import VisitError

from errors import ConfigSemanticError
from syntax import parse

STRING_OPEN = "[["
STRING_CLOSE = "]]"


class ValueBuilder(Transformer):
    """Преобразует поддерево значения в объекты Python.

    Числа становятся ``int``, строки — ``str``, массивы — ``list``,
    словари — ``dict``. Ссылки ``|имя|`` заменяются копией значения
    ранее объявленной константы.
    """

    def __init__(self, constants):
        """Запомнить таблицу уже объявленных констант."""
        super().__init__()
        self.constants = constants

    def number(self, children):
        """Число ``\\d+``."""
        return int(children[0])

    def string(self, children):
        """Строка ``[[...]]`` без ограничителей."""
        raw = str(children[0])
        return raw[len(STRING_OPEN):len(raw) - len(STRING_CLOSE)]

    def array(self, children):
        """Массив ``'( значение ... )``."""
        return list(children)

    def entry(self, children):
        """Элемент словаря ``имя : значение;`` в виде пары."""
        name, value = children
        return name, value

    def dictionary(self, children):
        """Словарь ``{ имя : значение; ... }``; повтор ключа — ошибка."""
        result = {}
        for name, value in children:
            if str(name) in result:
                raise ConfigSemanticError(
                    f"повторный ключ '{name}' в словаре",
                    name.line, name.column)
            result[str(name)] = value
        return result

    def const_ref(self, children):
        """Вычисление константы ``|имя|`` на этапе трансляции."""
        name = children[0]
        if str(name) not in self.constants:
            raise ConfigSemanticError(
                f"константа '{name}' не объявлена", name.line, name.column)
        return copy.deepcopy(self.constants[str(name)])


def build_value(tree, constants):
    """Вычислить значение поддерева ``tree`` с учётом констант."""
    try:
        return ValueBuilder(constants).transform(tree)
    except VisitError as error:
        raise error.orig_exc from None


def declare(declaration, constants):
    """Обработать объявление ``имя is значение``."""
    name, value_tree = declaration.children
    if str(name) in constants:
        raise ConfigSemanticError(
            f"константа '{name}' уже объявлена", name.line, name.column)
    constants[str(name)] = build_value(value_tree, constants)


def translate(text):
    """Транслировать текст и вернуть список значений верхнего уровня.

    Объявления констант обрабатываются по порядку: константа доступна
    только после своего объявления. Каждое значение верхнего уровня
    становится отдельным элементом результата (документом YAML).
    """
    constants = {}
    documents = []
    for statement in parse(text).children:
        if statement.data == "declaration":
            declare(statement, constants)
        else:
            documents.append(build_value(statement, constants))
    return documents
