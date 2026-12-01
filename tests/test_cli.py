"""Тесты вывода YAML и интерфейса командной строки."""

import io
import os
import tempfile
import unittest
from unittest import mock

import yaml

from errors import EXIT_ERROR, EXIT_OK
from main import main
from translator import translate
from yaml_output import to_yaml

EXAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "examples")
EXAMPLES = ("web_server", "curriculum")


def run_cli(argv):
    """Запустить приложение и вернуть (код, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, out, err)
    return code, out.getvalue(), err.getvalue()


def run_on_text(text):
    """Записать ``text`` во временный файл и запустить приложение."""
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "input.conf")
        with open(path, "w", encoding="utf-8") as source:
            source.write(text)
        return run_cli(["--input", path])


class YamlOutputTest(unittest.TestCase):
    """Формирование YAML."""

    def test_single_document(self):
        """Одно значение — документ без разделителя ``---``."""
        text = to_yaml([{"a": [1, "x"], "b": {}}])
        self.assertEqual(text, "a:\n- 1\n- x\nb: {}\n")

    def test_several_documents(self):
        """Несколько значений — поток документов."""
        self.assertEqual(to_yaml([1, [2]]), "--- 1\n---\n- 2\n")

    def test_no_documents(self):
        """Пустой ввод — пустой вывод."""
        self.assertEqual(to_yaml([]), "")

    def test_round_trip_keeps_types(self):
        """Строки, похожие на числа, остаются строками после YAML."""
        documents = translate(
            "{ a : [[42]]; b : 42; c : [[yes]]; d : [[1:30]]; e : [[]]; "
            "f : [[многострочная\nстрока]]; g : [[a: b]]; }")
        self.assertEqual(list(yaml.safe_load_all(to_yaml(documents))),
                         documents)

    def test_constants_without_anchors(self):
        """Повторно использованная константа не порождает якоря YAML."""
        text = to_yaml(translate("d is { a : 1; } '( |d| |d| )"))
        self.assertNotIn("&", text)
        self.assertNotIn("*", text)


class CliTest(unittest.TestCase):
    """Запуск из командной строки."""

    def test_translation_to_stdout(self):
        """Результат выводится в стандартный вывод."""
        code, out, err = run_on_text("x is 3 { size : |x|; }")
        self.assertEqual((code, out, err), (EXIT_OK, "size: 3\n", ""))

    def test_short_option(self):
        """Путь к файлу задаётся и ключом ``-i``."""
        path = os.path.join(EXAMPLES_DIR, "web_server.conf")
        code, out, err = run_cli(["-i", path])
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(out.startswith("server:"))
        self.assertEqual(err, "")

    def test_syntax_error_to_stderr(self):
        """Синтаксическая ошибка: сообщение в stderr и код 1."""
        code, out, err = run_on_text("{ a : 1 }")
        self.assertEqual((code, out), (EXIT_ERROR, ""))
        self.assertIn("строка 1, столбец 9", err)

    def test_missing_file(self):
        """Несуществующий файл."""
        code, out, err = run_cli(["-i", "/nonexistent/file.conf"])
        self.assertEqual((code, out), (EXIT_ERROR, ""))
        self.assertIn("не удалось прочитать файл", err)

    def test_not_utf8_file(self):
        """Файл не в кодировке UTF-8."""
        with tempfile.NamedTemporaryFile(suffix=".conf") as source:
            source.write(b"\xff\xfe\x00")
            source.flush()
            code, out, err = run_cli(["-i", source.name])
        self.assertEqual((code, out), (EXIT_ERROR, ""))
        self.assertIn("UTF-8", err)

    def test_input_is_required(self):
        """Без ключа ``--input`` argparse завершает работу с ошибкой."""
        with self.assertRaises(SystemExit) as context:
            with mock.patch("sys.stderr", io.StringIO()):
                main([])
        self.assertNotEqual(context.exception.code, EXIT_OK)


class ExamplesTest(unittest.TestCase):
    """Примеры конфигураций из разных предметных областей."""

    def test_examples_match_expected_yaml(self):
        """Вывод совпадает с эталонными файлами ``examples/*.yaml``."""
        for name in EXAMPLES:
            with self.subTest(example=name):
                path = os.path.join(EXAMPLES_DIR, name + ".conf")
                code, out, err = run_cli(["-i", path])
                expected_path = os.path.join(EXAMPLES_DIR, name + ".yaml")
                with open(expected_path, encoding="utf-8") as expected:
                    self.assertEqual((code, out, err),
                                     (EXIT_OK, expected.read(), ""))


if __name__ == "__main__":
    unittest.main()
