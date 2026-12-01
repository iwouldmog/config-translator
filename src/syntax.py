"""Синтаксический разбор учебного конфигурационного языка средствами Lark."""

import functools
import os

from lark import Lark
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedEOF,
    UnexpectedInput,
    UnexpectedToken,
)

from errors import ConfigSyntaxError

GRAMMAR_PATH = os.path.join(os.path.dirname(__file__), "grammar.lark")
END_OF_INPUT = "$END"
STRING_START_CHAR = "["

TOKEN_NAMES = {
    "_IS": "'is'",
    "_ARRAY_OPEN": "\"'(\"",
    "_RPAR": "')'",
    "_LBRACE": "'{'",
    "_RBRACE": "'}'",
    "_COLON": "':'",
    "_SEMICOLON": "';'",
    "_BAR": "'|'",
    "NAME": "имя",
    "NUMBER": "число",
    "STRING": "строка [[...]]",
    END_OF_INPUT: "конец файла",
}


@functools.lru_cache(maxsize=None)
def get_parser():
    """Создать (один раз) LALR-парсер по грамматике из grammar.lark."""
    with open(GRAMMAR_PATH, encoding="utf-8") as grammar:
        return Lark(grammar.read(), parser="lalr", lexer="basic",
                    propagate_positions=True)


def parse(text):
    """Разобрать ``text`` и вернуть дерево разбора Lark.

    Синтаксические ошибки преобразуются в :class:`ConfigSyntaxError`
    с номером строки и столбца.
    """
    try:
        return get_parser().parse(text)
    except UnexpectedInput as error:
        line, column = error_position(error, text)
        raise ConfigSyntaxError(describe_error(error), line, column) from None


def error_position(error, text):
    """Вернуть позицию ошибки; для конца файла — позицию за текстом."""
    if is_end_of_input(error):
        lines = text.split("\n")
        return len(lines), len(lines[-1]) + 1
    return error.line, error.column


def is_end_of_input(error):
    """Проверить, что ошибка вызвана неожиданным концом файла."""
    if isinstance(error, UnexpectedEOF):
        return True
    if isinstance(error, UnexpectedToken):
        return error.token.type == END_OF_INPUT
    return False


def describe_error(error):
    """Сформировать понятное сообщение о синтаксической ошибке."""
    if isinstance(error, UnexpectedCharacters):
        return describe_character(error.char)
    if is_end_of_input(error):
        message = "неожиданный конец файла"
    else:
        message = f"неожиданный элемент {str(error.token)!r}"
    expected = expected_tokens(error)
    if expected:
        message += f"; ожидалось: {expected}"
    return message


def describe_character(char):
    """Сообщение о символе, с которого не начинается ни один элемент."""
    if char == STRING_START_CHAR:
        return "незакрытая строка: после '[[' нет ']]'"
    return f"недопустимый символ {char!r}"


def expected_tokens(error):
    """Перечислить через запятую ожидавшиеся в месте ошибки элементы."""
    names = getattr(error, "expected", None)
    if not names:
        return ""
    return ", ".join(sorted(TOKEN_NAMES.get(name, name) for name in names))
