"""Генерация OpenAPI-спецификации Yandex Music API на основе библиотеки.

Каждый публичный метод ClientAsync вызывается с аргументами-заглушками без обращения к сети.
Пути, параметры и тела берутся из запросов, которые отправила бы библиотека, схемы ответов
из аннотаций методов и моделей, описания из docstring.

Результат записывается в source/_extra/api/openapi.json и публикуется по адресу /api/.
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Dict

sys.path.insert(0, str(Path(__file__).parent.parent))

from openapi_generator.spec import SpecBuilder

if TYPE_CHECKING:
    from openapi_generator.json_schema import JSONSchema

OUTPUT = Path(__file__).parent / 'source' / '_extra' / 'api' / 'openapi.json'


def main() -> None:
    """Генерация и запись спецификации."""
    spec = asyncio.run(SpecBuilder().build())

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    _ = OUTPUT.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='UTF-8')

    paths: Dict[str, JSONSchema] = spec['paths']
    schemas: Dict[str, JSONSchema] = spec['components']['schemas']
    operations = sum(len(methods) for methods in paths.values())
    print(f'OpenAPI: {len(paths)} путей, {operations} операций, {len(schemas)} схем')


if __name__ == '__main__':
    main()
