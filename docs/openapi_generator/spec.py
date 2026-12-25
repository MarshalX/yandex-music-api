"""Сборка OpenAPI-документа по методам ClientAsync."""

import inspect
import sys
from typing import Any, Callable, Dict, Iterator, List, Tuple

import yandex_music
from openapi_generator import docstrings, facts
from openapi_generator.annotations import SchemaBuilder
from openapi_generator.json_schema import JSONSchema
from openapi_generator.method import Method
from openapi_generator.operations import Operation, OperationCollector
from openapi_generator.recorder import Recorder
from openapi_generator.render import common_parameters, error_responses, render_operation, render_path
from yandex_music import ClientAsync


def public_methods() -> Iterator[str]:
    """Имена методов API без псевдонимов в camelCase и повторов."""
    seen: List[object] = []
    for name in sorted(dir(ClientAsync)):
        if name.startswith('_') or name in facts.SKIPPED_METHODS or not name.islower():
            continue
        function: object = getattr(ClientAsync, name)
        if inspect.iscoroutinefunction(function) and function not in seen:
            seen.append(function)
            yield name


class SpecBuilder:
    """Построение спецификации."""

    def __init__(self) -> None:
        """Создаёт построитель без эндпоинтов."""
        self._recorder = Recorder()
        self._schemas = SchemaBuilder()
        self._collector = OperationCollector(self._recorder, self._schemas)
        self._operations: Dict[Tuple[str, str, str], Operation] = {}
        self._tags: Dict[str, JSONSchema] = {}

    async def build(self) -> JSONSchema:
        """Сборка спецификации по всем публичным методам клиента."""
        for name in public_methods():
            method = Method(name, getattr(self._recorder.client, name))
            for operation in await self._collector.collect(method):
                self._register(operation)

        _ = self._schemas.build(yandex_music.InvocationInfo)
        paths = self._render_paths()
        return {
            'openapi': '3.1.0',
            'info': {
                'title': 'Yandex Music API',
                'version': yandex_music.__version__,
                'description': facts.DESCRIPTION,
                'contact': {'name': 'Ilya (Marshal)', 'url': facts.AUTHOR_URL},
                'license': {'name': 'LGPL-3.0', 'identifier': 'LGPL-3.0-only'},
            },
            'externalDocs': {'description': 'Документация библиотеки', 'url': facts.DOCS_URL},
            'servers': [{'url': facts.BASE_URL}],
            'security': [{'OAuth': []}],
            'tags': sorted(self._tags.values(), key=lambda tag: tag['name']),
            'paths': paths,
            'components': {
                'securitySchemes': {
                    'OAuth': {
                        'type': 'apiKey',
                        'in': 'header',
                        'name': 'Authorization',
                        'description': 'Значение вида `OAuth <token>`.',
                    }
                },
                'parameters': common_parameters(),
                'responses': error_responses(),
                'schemas': dict(sorted(self._schemas.schemas.items())),
            },
        }

    def _register(self, operation: Operation) -> None:
        """Добавление эндпоинта или объединение с тем же эндпоинтом другого метода."""
        key = (operation.server, operation.shape, operation.http_method)
        if key in self._operations:
            self._operations[key].absorb(operation)
            return

        for known in self._operations.values():
            if known.shape == operation.shape and known.path != operation.path:
                raise ValueError(f'Разные имена параметров: {known.path} и {operation.path}')
        self._operations[key] = operation

    def _render_paths(self) -> Dict[str, Dict[str, JSONSchema]]:
        paths: Dict[str, Dict[str, JSONSchema]] = {}
        for operation in sorted(self._operations.values(), key=lambda item: item.path):
            tag = self._add_tag(operation.method.func)
            paths.setdefault(render_path(operation), {})[operation.http_method] = render_operation(operation, tag)
        return paths

    def _add_tag(self, func: Callable[..., Any]) -> str:
        """Тег операции по docstring миксина, в котором объявлен метод."""
        mixin: type = getattr(sys.modules[func.__module__], func.__qualname__.split('.')[0])
        summary, description = docstrings.split_summary(mixin.__doc__)
        name = summary.rstrip('.')
        self._tags[name] = {'name': name, 'description': description}
        return name
