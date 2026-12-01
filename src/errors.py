"""Исключения и коды завершения транслятора."""

EXIT_OK = 0
EXIT_ERROR = 1


class TranslationError(Exception):
    """Ошибка трансляции с необязательной позицией во входном тексте."""

    def __init__(self, message, line=None, column=None):
        """Сохранить текст ошибки и её позицию (строка, столбец)."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        """Вернуть текст ошибки, дополненный позицией, если она известна."""
        if self.line is None:
            return self.message
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class ConfigSyntaxError(TranslationError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigSemanticError(TranslationError):
    """Смысловая ошибка: неизвестная константа, повтор имени и т. п."""
