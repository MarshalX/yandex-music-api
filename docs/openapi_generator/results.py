"""Схемы результатов по аннотациям методов и по тому, как методы разбирают ответ."""

import typing
from typing import Any, Dict, List

from openapi_generator import facts
from openapi_generator.annotations import NONE_TYPE, SEQUENCES, SchemaBuilder, union_options
from openapi_generator.json_schema import ANY, BOOLEAN, JSONSchema
from openapi_generator.method import Method
from openapi_generator.recorder import ProbeResult, Recorder

OK: JSONSchema = {'type': 'string', 'const': 'ok'}


class ResultSchemaBuilder:
    """Определяет схему результата, подставляя методу разные ответы."""

    def __init__(self, recorder: Recorder, schemas: SchemaBuilder) -> None:
        """Запоминает, через что вызывать методы и куда складывать модели."""
        self._recorder = recorder
        self._schemas = schemas

    async def build(self, method: Method, arguments: Dict[str, Any]) -> JSONSchema:
        """Схема результата: по аннотации метода и по тому, как он разбирает подставленный ответ."""
        annotation: Any = method.hints['return']
        if annotation is bool:
            return await self._status_schema(method, arguments)

        probe = ProbeResult({'probe': 1})
        _ = await self._recorder.run(method, arguments, probe)
        for_list = await self._recorder.run(method, arguments, [])
        returned = for_list.returned if for_list is not None else None
        schema = self._schemas.build(self._choose_annotation(annotation, is_list=isinstance(returned, list)))
        if len(probe.keys_read) == 0:
            return schema
        return {'type': 'object', 'properties': dict.fromkeys(probe.keys_read, schema)}

    @staticmethod
    def _choose_annotation(annotation: Any, *, is_list: bool) -> Any:
        """Тип результата вызова, если метод возвращает и список, и модель. None означает отсутствие данных."""
        options = [option for option in union_options(annotation) if option is not NONE_TYPE]
        lists = [option for option in options if typing.get_origin(option) in SEQUENCES]
        if 0 < len(lists) < len(options):
            options = [option for option in options if (option in lists) == is_list]
        union: Any = typing.Union
        return union[tuple(options)]

    async def _status_schema(self, method: Method, arguments: Dict[str, Any]) -> JSONSchema:
        """Схема ответа, по которому метод определяет успех."""

        async def is_success(result: Any) -> bool:
            recording = await self._recorder.run(method, arguments, result)
            return recording is not None and recording.returned is True

        if await is_success('unknown'):
            return ANY

        options: List[JSONSchema] = [OK] if await is_success('ok') else []
        probe = ProbeResult('ok')
        if await is_success(probe):
            is_status = len(probe.keys_read) > 0 and not await is_success(ProbeResult('unknown'))
            value: JSONSchema = OK if is_status else BOOLEAN
            properties = {key: facts.RESULT_FIELDS.get(key, value) for key in probe.keys_read}
            options.append({'type': 'object', 'properties': properties} if len(properties) > 0 else {'type': 'object'})
        if len(options) == 0:
            raise RuntimeError(f'{method.name}: не найден ответ, который метод считает успешным')
        return options[0] if len(options) == 1 else {'anyOf': options}
