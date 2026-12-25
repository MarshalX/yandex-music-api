"""Разбор docstring в стиле Google."""

import inspect
import re
from typing import Dict, List, Optional, Tuple

_SECTIONS = r'\n\s*(?:Args|Returns|Raises|Yields|Attributes|Note|Notes|Warning|Example|Examples):'
_KNOWN_VALUES = re.compile(r'(?:Известные|Доступные) значения([^:]*):\s*(.*?)(?:\.(?=\s|$)|$)')


def clean(doc: Optional[str]) -> str:
    """Текст docstring без отступов, роли Sphinx заменены на Markdown-код."""
    text = inspect.cleandoc(doc if doc is not None else '')
    text = re.sub(r':\w+:`~?([^`]+)`', r'`\1`', text)
    return text.replace('``', '`')


def split_summary(doc: Optional[str]) -> Tuple[str, str]:
    """Краткое и подробное описание без секций Args, Returns и других."""
    head = re.split(_SECTIONS, clean(doc))[0]
    summary, _, description = head.strip().partition('\n\n')
    return ' '.join(summary.split()), description.strip()


def parse_section(doc: Optional[str], section: str) -> Dict[str, str]:
    """Описания элементов секции, например `Args` или `Attributes`."""
    match = re.search(rf'^{section}:\n((?:[ ]{{4}}.*\n?|\n)*)', clean(doc), re.MULTILINE)
    if match is None:
        return {}

    result: Dict[str, str] = {}
    for item in re.split(r'^[ ]{4}(?=\S)', match.group(1), flags=re.MULTILINE):
        text = ' '.join(item.replace('\\\n', '\n').split())
        parts = re.match(r'(\w+) \(.*?\)(?:, optional)?:\s*(.*)', text)
        if parts is not None:
            result[parts.group(1)] = parts.group(2)
    return result


def known_values(doc: Optional[str]) -> Dict[str, List[str]]:
    """Известные значения полей и аргументов, перечисленные в примечаниях."""
    result: Dict[str, List[str]] = {}
    for paragraph in re.split(r'\n\s*\n', clean(doc)):
        for names, values in _KNOWN_VALUES.findall(' '.join(paragraph.split())):
            subject = re.sub(r'\s+для страницы.*', '', names)
            fields: List[str] = re.findall(r'`(\w+)`', subject)
            if len(fields) == 0:
                fields = re.findall(r'(?<![\w.])([a-z]\w*)\s*$', subject)
            for name in fields:
                known = result.setdefault(name.rstrip('_'), [])
                known.extend(value for value in _split_values(paragraph, values) if value not in known)
    return result


def _split_values(paragraph: str, values: str) -> List[str]:
    if values.startswith('- '):
        return re.findall(r'^\s*- `([^`]+)`', paragraph, re.MULTILINE)
    return re.findall(r'`([^`]+)`', values)


def snake_case(key: str) -> str:
    """Перевод ключа запроса в имя аргумента."""
    return re.sub(r'(?<=[a-z0-9])([A-Z])', r'_\1', key).replace('-', '_').lower()
