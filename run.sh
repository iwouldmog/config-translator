#!/bin/sh
# Запуск транслятора учебного конфигурационного языка в YAML.
# Все аргументы передаются приложению без изменений.
DIR="$(dirname "$0")"
PYTHON="${PYTHON:-$DIR/.venv/bin/python}"
exec "$PYTHON" "$DIR/src/main.py" "$@"
