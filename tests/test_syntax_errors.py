"""Тесты выявления синтаксических ошибок."""

import unittest

from errors import ConfigSyntaxError
from translator import translate


class SyntaxErrorTest(unittest.TestCase):
    """Каждая синтаксическая ошибка сообщается с позицией."""

    def assert_syntax_error(self, text, fragment, line, column):
        """Проверить синтаксическую ошибку, её текст и позицию."""
        with self.assertRaises(ConfigSyntaxError) as context:
            translate(text)
        error = context.exception
        self.assertIn(fragment, error.message)
        self.assertEqual((error.line, error.column), (line, column))

    def test_missing_semicolon(self):
        """После значения в словаре обязательна ``;``."""
        self.assert_syntax_error("{ a : 1 }", "неожиданный элемент '}'",
                                 1, 9)

    def test_missing_colon(self):
        """Между именем и значением обязательно ``:``."""
        self.assert_syntax_error("{ a 1; }", "ожидалось: ':'", 1, 5)

    def test_unclosed_dictionary(self):
        """Словарь без ``}``."""
        self.assert_syntax_error("{ a : 1;\n", "неожиданный конец файла",
                                 2, 1)

    def test_unclosed_array(self):
        """Массив без ``)``."""
        self.assert_syntax_error("'( 1 2", "неожиданный конец файла", 1, 7)

    def test_unclosed_string(self):
        """Строка без ``]]``."""
        self.assert_syntax_error("{ s : [[abc; }", "незакрытая строка",
                                 1, 7)

    def test_unexpected_closing(self):
        """Лишняя закрывающая скобка."""
        self.assert_syntax_error("'( 1 ) )", "неожиданный элемент ')'",
                                 1, 8)

    def test_uppercase_name(self):
        """Имена записываются только строчными буквами."""
        self.assert_syntax_error("Port is 1", "недопустимый символ 'P'",
                                 1, 1)

    def test_digit_in_name(self):
        """Цифры в именах недопустимы."""
        self.assert_syntax_error("{ a1 : 2; }", "ожидалось: ':'", 1, 4)

    def test_keyword_as_name(self):
        """``is`` — ключевое слово, а не имя."""
        self.assert_syntax_error("is is 5", "неожиданный элемент 'is'",
                                 1, 1)

    def test_declaration_without_value(self):
        """Объявление без значения."""
        self.assert_syntax_error("x is", "неожиданный конец файла", 1, 5)

    def test_name_without_declaration(self):
        """Имя вне словаря допустимо только в объявлении."""
        self.assert_syntax_error("x 5", "ожидалось: 'is'", 1, 3)

    def test_negative_number(self):
        """Числа неотрицательные: знак ``-`` недопустим."""
        self.assert_syntax_error("-5", "недопустимый символ '-'", 1, 1)

    def test_quote_without_paren(self):
        """Массив открывается слитным ``'(``."""
        self.assert_syntax_error("' ( 1 )", "недопустимый символ", 1, 1)

    def test_parenthesis_without_quote(self):
        """Скобка без апострофа не открывает массив."""
        self.assert_syntax_error("( 1 )", "недопустимый символ '('", 1, 1)

    def test_unclosed_constant_reference(self):
        """Вычисление константы без закрывающей ``|``."""
        self.assert_syntax_error("x is 1 '( |x )",
                                 "ожидалось: '|'", 1, 14)

    def test_declaration_inside_dictionary(self):
        """Объявления допустимы только на верхнем уровне."""
        self.assert_syntax_error("{ x is 1; }", "неожиданный элемент 'is'",
                                 1, 5)

    def test_error_on_later_line(self):
        """Позиция считается с учётом переводов строк."""
        self.assert_syntax_error("{\n  a : 1;\n  b : ;\n}",
                                 "неожиданный элемент ';'", 3, 7)


if __name__ == "__main__":
    unittest.main()
