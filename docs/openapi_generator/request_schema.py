"""Схемы параметров и тел запросов по значениям, которые передала библиотека."""

import dataclasses
import json
import re
from functools import reduce
from typing import Any, Dict, List, Optional

from openapi_generator import facts
from openapi_generator.annotations import SchemaBuilder
from openapi_generator.json_schema import (
    ANY,
    BOOLEAN,
    DATE_TIME,
    INTEGER,
    NULL,
    STRING,
    JSONSchema,
    merge,
    merge_text,
    reference,
    with_examples,
)
from openapi_generator.method import Method

_DATE_TIME = re.compile(r'\d{4}-\d\d-\d\dT[\d:.]+(?:Z|[+-]\d\d:\d\d)')


@dataclasses.dataclass
class Field:
    """Параметр запроса или поле формы."""

    schema: JSONSchema
    description: str = ''
    required: bool = False
    is_joined: bool = False


class RequestSchemaBuilder:
    """Схемы запроса одного метода."""

    def __init__(self, method: Method, schemas: SchemaBuilder) -> None:
        """Запоминает метод, заглушки которого нужно искать в запросе."""
        self._method = method
        self._schemas = schemas

    def text_fields(self, values: Dict[str, Any]) -> Dict[str, Field]:
        """Query-параметры или поля формы."""
        return {key: self._text_field(key, value) for key, value in values.items() if value is not None}

    def _text_field(self, key: str, value: Any) -> Field:
        if key in facts.COMPUTED_VALUES:
            schema, description = facts.COMPUTED_VALUES[key]
            return Field(dict(schema), description, required=True)

        is_joined = isinstance(value, str) and len(self._split_joined(value)) > 1
        description = self.describe(key, value)
        schema = self._annotate(key, value, self._text(value), description)
        return Field(schema, description, self._is_required(key, value), is_joined)

    def _split_joined(self, value: str) -> List[str]:
        """Заглушки, перечисленные через запятую. Пустой список, если строка устроена иначе."""
        parts = value.split(',')
        return parts if all(self._method.placeholders.find(part) is not None for part in parts) else []

    def _text(self, value: Any) -> JSONSchema:
        """Значение из URL или формы."""
        if isinstance(value, list):
            return {'type': 'array', 'items': self._merge_text_items(value)}

        text = str(value)
        placeholder = self._method.placeholders.find(text)
        if placeholder is not None:
            schema = self._schemas.build(placeholder.type)
            return STRING if schema == ANY else schema

        parts = self._split_joined(text)
        if len(parts) > 1:
            return {'type': 'array', 'items': self._merge_text_items(parts)}
        if text.lower() in {'true', 'false'}:
            return BOOLEAN
        if text.startswith(('[{', '{"')):
            return {
                'type': 'string',
                'contentMediaType': 'application/json',
                'contentSchema': self.json_value(json.loads(text)),
            }
        return self._plain_string(text)

    def _merge_text_items(self, values: List[Any]) -> JSONSchema:
        return reduce(merge_text, [self._text(value) for value in values])

    def _plain_string(self, text: str) -> JSONSchema:
        """Строка, которая не совпадает с заглушкой: вычисленная, составная или постоянная."""
        if _DATE_TIME.fullmatch(text) is not None:
            return DATE_TIME
        if text.isdigit():
            return INTEGER
        if any(placeholder is not None for _, placeholder in self._method.placeholders.split(text)):
            return STRING
        return {'type': 'string', 'const': text}

    def json_value(self, value: Any) -> JSONSchema:
        """Значение JSON-тела."""
        if value is None:
            return NULL
        if isinstance(value, dict):
            return self._json_object(value)
        if isinstance(value, list):
            items = [self.json_value(item) for item in value]
            return {'type': 'array', 'items': reduce(merge, items) if len(items) > 0 else ANY}
        if isinstance(value, (bool, int, float)):
            return self._schemas.build(type(value))
        placeholder = self._method.placeholders.find(value)
        if placeholder is None:
            return self._plain_string(value)
        return ANY if self._schemas.build(placeholder.type) == ANY else STRING

    def _json_object(self, value: Dict[str, Any]) -> JSONSchema:
        """Объект: модель, словарь с произвольными ключами или набор полей."""
        found = self._method.placeholders.find_model(value)
        if found is not None:
            model, added = found
            _ = self._schemas.build(model)
            link = reference('schemas', model.__name__)
            extra = {key: value[key] for key in added}
            return link if len(extra) == 0 else {'allOf': [link, self._properties(extra)]}

        keys = list(value)
        if len(keys) == 1 and self._method.placeholders.find(keys[0]) is not None:
            return {'type': 'object', 'additionalProperties': self.json_value(value[keys[0]])}
        return self._properties(value)

    def _properties(self, value: Dict[str, Any]) -> JSONSchema:
        properties: Dict[str, JSONSchema] = {}
        for key, item in value.items():
            description = self.describe(key, item)
            schema = self._annotate(key, item, self.json_value(item), description)
            properties[key] = {**schema, 'description': description} if description != '' else schema
        return {
            'type': 'object',
            'properties': properties,
            'required': [key for key in properties if self._is_required(key, value[key])],
        }

    def _source(self, key: str, value: Any) -> Optional[str]:
        """Аргумент метода, из которого получено значение."""
        argument = self._method.argument_for(key)
        if argument is not None:
            return argument

        first = value[0] if isinstance(value, list) and len(value) > 0 else value
        if isinstance(first, str) and len(self._split_joined(first)) > 0:
            first = self._split_joined(first)[0]
        placeholder = None if isinstance(first, (dict, bool)) else self._method.placeholders.find(first)
        return placeholder.argument if placeholder is not None else None

    def _is_required(self, key: str, value: Any) -> bool:
        """Обязательно ли значение, которое библиотека отправляет при любом вызове."""
        argument = self._source(key, value)
        return argument is None or not self._method.is_optional(argument)

    def _annotate(self, key: str, value: Any, schema: JSONSchema, description: str) -> JSONSchema:
        """Добавление формата даты и известных значений аргумента."""
        if schema.get('type') == 'string' and 'ISO 8601' in description:
            schema = {**schema, 'format': 'date-time'}
        argument = self._source(key, value)
        if argument is None:
            return schema

        values = list(self._method.known_values_of(argument))
        default = self._method.defaults.get(argument)
        if isinstance(default, str) and default != '' and default not in values and 'items' not in schema:
            values.insert(0, default)
        return with_examples(schema, values)

    def describe(self, key: str, value: Any) -> str:
        """Описание из docstring метода, значение по умолчанию и формат составной строки."""
        argument = self._source(key, value)
        text = self._method.docs.get(argument, '') if argument is not None else ''
        if text == '' or text.startswith('TODO'):
            text = facts.KEY_DESCRIPTIONS.get(key, '')

        sentences = [text, self._describe_default(argument), self._describe_format(value)]
        return ' '.join(sentence for sentence in sentences if sentence != '')

    def _describe_default(self, argument: Optional[str]) -> str:
        default = self._method.defaults.get(argument) if argument is not None else None
        if type(default) not in (bool, int, float, str) or default == '':
            return ''
        shown = str(default).lower() if isinstance(default, bool) else default
        return f'Библиотека по умолчанию отправляет `{shown}`.'

    def _describe_format(self, value: Any) -> str:
        """Шаблон строки, которую библиотека собирает из нескольких аргументов."""
        if not isinstance(value, str) or value.startswith(('{', '[')) or len(self._split_joined(value)) > 0:
            return ''
        parts = self._method.placeholders.split(value)
        if all(placeholder is None for _, placeholder in parts):
            return ''
        template = ''.join(text if item is None else f'{{{item.argument}}}' for text, item in parts)
        return f'Формат: `{template}`.'
