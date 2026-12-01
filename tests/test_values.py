"""Тесты трансляции значений: числа, строки, массивы, словари."""

import unittest

from translator import translate


def single(text):
    """Транслировать текст с единственным значением верхнего уровня."""
    (value,) = translate(text)
    return value


class NumberTest(unittest.TestCase):
    """Числа ``\\d+``."""

    def test_number(self):
        """Целое число становится int."""
        self.assertEqual(single("42"), 42)

    def test_zero_and_leading_zeros(self):
        """Ноль и ведущие нули допустимы."""
        self.assertEqual(single("0"), 0)
        self.assertEqual(single("007"), 7)

    def test_big_number(self):
        """Длинные числа не теряют точность."""
        self.assertEqual(single("123456789012345678901234567890"),
                         123456789012345678901234567890)


class StringTest(unittest.TestCase):
    """Строки ``[[...]]``."""

    def test_string(self):
        """Ограничители ``[[`` и ``]]`` отбрасываются."""
        self.assertEqual(single("[[Это строка]]"), "Это строка")

    def test_empty_string(self):
        """Пустая строка."""
        self.assertEqual(single("[[]]"), "")

    def test_spaces_are_kept(self):
        """Пробелы внутри строки сохраняются."""
        self.assertEqual(single("[[  a  b ]]"), "  a  b ")

    def test_multiline_string(self):
        """Строка может занимать несколько строк."""
        self.assertEqual(single("[[a\nb]]"), "a\nb")

    def test_special_characters(self):
        """Внутри строки допустимы символы самого языка."""
        text = "[[ { } ; : '( ) |x| is 12 [ ] ]]"
        self.assertEqual(single(text), " { } ; : '( ) |x| is 12 [ ] ")


class ArrayTest(unittest.TestCase):
    """Массивы ``'( значение ... )``."""

    def test_empty_array(self):
        """Пустой массив."""
        self.assertEqual(single("'()"), [])

    def test_numbers(self):
        """Массив чисел."""
        self.assertEqual(single("'( 1 2 3 )"), [1, 2, 3])

    def test_mixed_values(self):
        """Массив значений разных типов."""
        text = "'( 1 [[two]] '( 3 ) { four : 4; } )"
        self.assertEqual(single(text), [1, "two", [3], {"four": 4}])

    def test_nested_arrays(self):
        """Глубоко вложенные массивы."""
        self.assertEqual(single("'('('('())))"), [[[[]]]])

    def test_without_spaces(self):
        """Пробелы между элементами необязательны, где нет слияния."""
        self.assertEqual(single("'([[a]][[b]]'(1))"), ["a", "b", [1]])


class DictionaryTest(unittest.TestCase):
    """Словари ``{ имя : значение; ... }``."""

    def test_empty_dictionary(self):
        """Пустой словарь."""
        self.assertEqual(single("{}"), {})

    def test_entries(self):
        """Порядок ключей сохраняется."""
        result = single("{ b : 1; a : [[x]]; _c_d : '( 2 ); }")
        self.assertEqual(result, {"b": 1, "a": "x", "_c_d": [2]})
        self.assertEqual(list(result), ["b", "a", "_c_d"])

    def test_nested_dictionaries(self):
        """Словари, вложенные в словари и массивы."""
        text = "{ a : { b : { c : '( { d : 1; } ); }; }; }"
        self.assertEqual(single(text), {"a": {"b": {"c": [{"d": 1}]}}})

    def test_multiline_layout(self):
        """Произвольное расположение по строкам и отступы."""
        text = "{\n  name : [[x]];\n\tsize :\n 3 ;\n}\n"
        self.assertEqual(single(text), {"name": "x", "size": 3})


class DocumentsTest(unittest.TestCase):
    """Значения верхнего уровня."""

    def test_empty_input(self):
        """Пустой ввод не содержит документов."""
        self.assertEqual(translate(""), [])
        self.assertEqual(translate(" \n\t"), [])

    def test_several_values(self):
        """Несколько значений верхнего уровня — несколько документов."""
        self.assertEqual(translate("1 [[a]] '() {}"), [1, "a", [], {}])


if __name__ == "__main__":
    unittest.main()
