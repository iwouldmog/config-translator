"""Тесты объявления и вычисления констант на этапе трансляции."""

import unittest

from errors import ConfigSemanticError
from translator import translate


class DeclarationTest(unittest.TestCase):
    """Объявление ``имя is значение`` и вычисление ``|имя|``."""

    def test_declaration_alone_gives_no_output(self):
        """Объявление само по себе не попадает в результат."""
        self.assertEqual(translate("x is 1"), [])

    def test_each_value_kind(self):
        """Константой может быть значение любого типа."""
        text = ("n is 5 s is [[str]] a is '( 1 ) d is { k : 2; } "
                "'( |n| |s| |a| |d| )")
        self.assertEqual(translate(text), [[5, "str", [1], {"k": 2}]])

    def test_constant_at_top_level(self):
        """Вычисление константы может быть значением верхнего уровня."""
        self.assertEqual(translate("x is [[v]] |x|"), ["v"])

    def test_nested_usage(self):
        """Константа подставляется на любой глубине вложенности."""
        text = "x is 7 { a : '( { b : '( |x| ); } ); }"
        self.assertEqual(translate(text), [{"a": [{"b": [7]}]}])

    def test_constant_from_constants(self):
        """Константа может вычисляться через ранее объявленные."""
        text = ("port is 80 host is { port : |port|; } "
                "hosts is '( |host| |host| ) |hosts|")
        expected = [[{"port": 80}, {"port": 80}]]
        self.assertEqual(translate(text), expected)

    def test_copies_are_independent(self):
        """Каждое вычисление даёт отдельную копию значения."""
        first, second = translate("d is { a : 1; } |d| |d|")
        self.assertEqual(first, second)
        self.assertIsNot(first, second)

    def test_names_with_underscores(self):
        """Имена состоят из строчных латинских букв и ``_``."""
        self.assertEqual(translate("_ is 1 a_b_ is 2 '( |_| |a_b_| )"),
                         [[1, 2]])

    def test_keyword_prefix_in_name(self):
        """Имя может начинаться с ``is``, если не совпадает с ним."""
        self.assertEqual(translate("island is 1 |island|"), [1])

    def test_constant_name_as_dictionary_key(self):
        """Имя константы как ключ словаря не вызывает подстановку."""
        self.assertEqual(translate("x is 1 { x : 2; }"), [{"x": 2}])


class ConstantErrorTest(unittest.TestCase):
    """Ошибки при работе с константами."""

    def assert_semantic_error(self, text, fragment, line, column):
        """Проверить смысловую ошибку, её текст и позицию."""
        with self.assertRaises(ConfigSemanticError) as context:
            translate(text)
        error = context.exception
        self.assertIn(fragment, error.message)
        self.assertEqual((error.line, error.column), (line, column))

    def test_undefined_constant(self):
        """Ссылка на необъявленную константу."""
        self.assert_semantic_error("{ a : |nope|; }", "'nope' не объявлена",
                                   1, 8)

    def test_use_before_declaration(self):
        """Константа недоступна до своего объявления."""
        self.assert_semantic_error("|x|\nx is 1", "'x' не объявлена", 1, 2)

    def test_self_reference(self):
        """Константа не может ссылаться на себя."""
        self.assert_semantic_error("x is '( |x| )", "'x' не объявлена",
                                   1, 10)

    def test_redeclaration(self):
        """Повторное объявление константы."""
        self.assert_semantic_error("x is 1\nx is 2", "'x' уже объявлена",
                                   2, 1)

    def test_duplicate_key(self):
        """Повторный ключ в словаре."""
        self.assert_semantic_error("{ a : 1;\n  a : 2; }",
                                   "повторный ключ 'a'", 2, 3)

    def test_message_contains_position(self):
        """Строковое представление ошибки содержит позицию."""
        with self.assertRaises(ConfigSemanticError) as context:
            translate("\n\n  |zz|")
        self.assertEqual(str(context.exception),
                         "строка 3, столбец 4: константа 'zz' не объявлена")


if __name__ == "__main__":
    unittest.main()
