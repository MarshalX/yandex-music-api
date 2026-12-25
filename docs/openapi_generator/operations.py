"""Эндпоинты, которые вызывает метод клиента."""

import dataclasses
import re
from typing import Any, Dict, List, Optional, Tuple

from openapi_generator import facts
from openapi_generator.annotations import SchemaBuilder
from openapi_generator.json_schema import ANY, JSONSchema, apply_omitted, merge, merge_contents, merge_text
from openapi_generator.method import Method
from openapi_generator.recorder import Recorder, Recording
from openapi_generator.request_schema import Field, RequestSchemaBuilder
from openapi_generator.results import ResultSchemaBuilder

Fields = Dict[str, Field]


@dataclasses.dataclass
class Operation:
    """Накопленное описание одного эндпоинта."""

    method: Method
    operation_id: str
    server: str
    path: str
    http_method: str
    arguments: Dict[str, Any]
    path_parameters: Fields = dataclasses.field(default_factory=dict)
    query: Fields = dataclasses.field(default_factory=dict)
    form: Fields = dataclasses.field(default_factory=dict)
    json_body: Optional[JSONSchema] = None
    file_field: Optional[str] = None
    headers: Dict[str, str] = dataclasses.field(default_factory=dict)
    result: JSONSchema = dataclasses.field(default_factory=lambda: ANY)
    allow_empty: bool = False
    library_methods: List[str] = dataclasses.field(default_factory=list)
    foreign_arguments: List[str] = dataclasses.field(default_factory=list)

    @property
    def is_api(self) -> bool:
        """Относится ли эндпоинт к основному серверу, а не к серверу авторизации."""
        return self.server == facts.BASE_URL

    @property
    def shape(self) -> str:
        """Путь без имён параметров."""
        return re.sub(r'{\w+}', '{}', self.path)

    @property
    def required_arguments(self) -> List[str]:
        """Аргументы, без которых метод не вызовет именно этот эндпоинт."""
        required = set(self.method.required)
        if self.operation_id != self.method.name:
            required |= set(self.path_parameters) - {'user_id'}
        return [name for name in self.method.defaults if name in required]

    @property
    def optional_arguments(self) -> List[str]:
        """Остальные аргументы, кроме тех, что переключают метод на другой эндпоинт."""
        excluded = {*self.required_arguments, *self.foreign_arguments}
        return [name for name in self.method.defaults if name not in excluded]

    def matches(self, http_method: str, path: str) -> bool:
        """Совпадает ли эндпоинт, в том числе с подставленным в путь значением аргумента по умолчанию."""
        pattern = re.sub(r'\\{\w+\\}', '[^/]+', re.escape(self.path))
        return self.http_method == http_method and re.fullmatch(pattern, path) is not None

    def absorb(self, other: 'Operation') -> None:
        """Добавление того же эндпоинта, найденного в другом методе."""
        self.library_methods.append(other.method.name)
        self.result = merge(self.result, other.result)
        for fields, new in ((self.query, other.query), (self.form, other.form)):
            for name, field in new.items():
                known = fields.setdefault(name, dataclasses.replace(field, required=False))
                known.schema = merge_contents(known.schema, field.schema)


def split_url(url: str) -> Tuple[str, str]:
    """Разделение URL на сервер и путь."""
    match = re.fullmatch(r'(https?://[^/]+)(/[^?]*)', url)
    if match is None:
        raise ValueError(f'Неожиданный адрес запроса: {url}')
    return match.group(1), match.group(2).replace('//', '/')


def merge_fields(fields: Fields, new: Fields) -> None:
    """Добавление параметров ещё одного вызова с теми же аргументами."""
    for key, field in new.items():
        if key not in fields:
            fields[key] = field
            continue
        fields[key].schema = merge_text(fields[key].schema, field.schema)
        fields[key].is_joined = fields[key].is_joined or field.is_joined


def apply_omitted_fields(fields: Fields, omitted: Fields) -> None:
    """Уточнение параметров по вызову без части аргументов: отсутствующие в нём необязательны."""
    for key, field in fields.items():
        field.required = field.required and key in omitted
    for key, field in omitted.items():
        field.required = field.required and key in fields
        _ = fields.setdefault(key, field)


class OperationCollector:
    """Вызывает метод с разными аргументами и собирает эндпоинты, к которым он обращается."""

    def __init__(self, recorder: Recorder, schemas: SchemaBuilder) -> None:
        """Запоминает, через что вызывать методы и куда складывать модели."""
        self._recorder = recorder
        self._schemas = schemas
        self._results = ResultSchemaBuilder(recorder, schemas)

    async def collect(self, method: Method) -> List[Operation]:
        """Все эндпоинты метода. Первым идёт эндпоинт с наименьшим числом параметров пути."""
        full = await self._recorder.with_all_arguments(method)
        omitted = await self._recorder.with_omitted_arguments(method, full[0].arguments)

        operations: List[Operation] = []
        for recording in full:
            self._add_recording(operations, method, recording, is_omitted=False)
        for recording in omitted:
            self._add_recording(operations, method, recording, is_omitted=True)

        operations.sort(key=lambda operation: len(operation.path_parameters))
        self._name_variants(operations)
        for operation in operations:
            operation.result = await self._results.build(method, operation.arguments)
        return operations

    @staticmethod
    def _name_variants(operations: List[Operation]) -> None:
        """Различие эндпоинтов одного метода по аргументам, которые есть только в их путях."""
        main = operations[0]
        for operation in operations[1:]:
            extra = [name for name in operation.path_parameters if name not in main.path_parameters]
            operation.operation_id = f'{operation.method.name}_by_{"_and_".join(extra)}'

        in_paths = {name for operation in operations for name in operation.path_parameters}
        for operation in operations:
            operation.foreign_arguments = sorted(in_paths - set(operation.path_parameters))

    def _add_recording(
        self, operations: List[Operation], method: Method, recording: Recording, *, is_omitted: bool
    ) -> None:
        call = recording.call
        server, raw_path = split_url(call.url)
        parts = method.placeholders.split(raw_path)
        path = ''.join(text if item is None else f'{{{item.argument}}}' for text, item in parts)

        operation = next((item for item in operations if item.matches(call.http_method, path)), None)
        is_first = operation is None
        if operation is None:
            operation = Operation(method, method.name, server, path, call.http_method, recording.arguments)
            operations.append(operation)
        operation.allow_empty = operation.allow_empty or call.allow_empty
        operation.file_field = call.file_field
        operation.headers.update(call.headers)

        builder = RequestSchemaBuilder(method, self._schemas)
        for text, item in parts:
            if item is not None and f'{{{item.argument}}}' in operation.path:
                field = Field(self._schemas.build(item.type), builder.describe(item.argument, text), required=True)
                merge_fields(operation.path_parameters, {item.argument: field})

        add_fields = apply_omitted_fields if is_omitted and not is_first else merge_fields
        add_fields(operation.query, builder.text_fields(call.params))
        add_fields(operation.form, builder.text_fields(call.form))

        if call.json is not None:
            add_json = apply_omitted if is_omitted else merge
            body = builder.json_value(call.json)
            operation.json_body = body if operation.json_body is None else add_json(operation.json_body, body)
