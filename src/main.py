"""Точка входа: трансляция учебного конфигурационного языка в YAML."""

import argparse
import sys

from errors import EXIT_ERROR, EXIT_OK, TranslationError
from translator import translate
from yaml_output import to_yaml


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confyaml",
        description="Транслятор учебного конфигурационного языка в YAML.")
    parser.add_argument(
        "-i", "--input", required=True, metavar="ПУТЬ",
        help="путь к входному файлу на учебном конфигурационном языке")
    return parser


def read_source(path):
    """Прочитать входной файл в кодировке UTF-8."""
    try:
        with open(path, encoding="utf-8") as source:
            return source.read()
    except OSError as error:
        raise TranslationError(
            f"не удалось прочитать файл '{path}': {error.strerror}") from None
    except UnicodeDecodeError:
        raise TranslationError(
            f"файл '{path}' не в кодировке UTF-8") from None


def main(argv=None, out=None, err=None):
    """Выполнить трансляцию и вернуть код завершения."""
    out = out or sys.stdout
    err = err or sys.stderr
    args = build_arg_parser().parse_args(argv)
    try:
        documents = translate(read_source(args.input))
    except TranslationError as error:
        print(f"Ошибка: {error}", file=err)
        return EXIT_ERROR
    out.write(to_yaml(documents))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
