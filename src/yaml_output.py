"""Формирование выходного текста на языке YAML."""

import yaml

SINGLE_DOCUMENT = 1


def to_yaml(documents):
    """Преобразовать список значений в текст YAML.

    Одно значение выводится как обычный документ, несколько —
    как поток документов, разделённых ``---``.
    """
    return yaml.safe_dump_all(
        documents,
        explicit_start=len(documents) > SINGLE_DOCUMENT,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
