"""Описание эндпоинтов в формате OpenAPI."""

import dataclasses
import inspect
import re
from typing import Dict, List, Optional

from openapi_generator import docstrings, facts
from openapi_generator.annotations import camel_case
from openapi_generator.json_schema import ANY, STRING, JSONSchema, drop_empty_required, reference
from openapi_generator.operations import Operation
from openapi_generator.request_schema import Field
from openapi_generator.samples import code_samples
from yandex_music import ClientAsync
from yandex_music.utils.request_base import HEADERS

_ALWAYS_SENT = 'В библиотеке аргумент необязателен, но поле отправляется всегда.'


def library_headers() -> Dict[str, str]:
    """Заголовки, которые библиотека отправляет в каждом запросе к API, кроме авторизации."""
    language = inspect.signature(ClientAsync.__init__).parameters['language'].default
    return {**HEADERS, 'Accept-Language': str(language)}


def common_parameters() -> Dict[str, JSONSchema]:
    """Описания заголовков, общих для всех запросов."""
    return {name: _header(name, value) for name, value in library_headers().items()}


def error_responses() -> Dict[str, JSONSchema]:
    """Ответы с ошибками в том виде, в котором их читает библиотека."""
    api_error: Dict[str, JSONSchema] = {
        'invocationInfo': reference('schemas', 'InvocationInfo'),
        'error': {'description': 'Код ошибки.'},
        'errorDescription': {**STRING, 'description': 'Описание ошибки.'},
    }
    oauth_error: Dict[str, JSONSchema] = {
        'error': {**STRING, 'description': 'Код ошибки, например `authorization_pending`.'},
        'error_description': {**STRING, 'description': 'Описание ошибки.'},
    }
    return {
        'Error': {
            'description': 'Ошибка API.',
            'content': _content('application/json', {'type': 'object', 'properties': api_error}),
        },
        'OAuthError': {
            'description': 'Ошибка сервера авторизации.',
            'content': _content('application/json', {'type': 'object', 'properties': oauth_error}),
        },
    }


def render_path(operation: Operation) -> str:
    """Путь с именами параметров в camelCase."""
    return re.sub(r'{(\w+)}', lambda match: f'{{{camel_case(match.group(1))}}}', operation.path)


def render_operation(operation: Operation, tag: str) -> JSONSchema:
    """Описание операции."""
    method = operation.method
    summary, description = docstrings.split_summary(method.func.__doc__)
    docs_link = f'Метод библиотеки: [`Client.{method.name}`]({method.docs_url})'
    parameters = _parameters(operation)
    body = _body(operation)

    result: JSONSchema = {
        'operationId': operation.operation_id,
        'summary': summary,
        'description': f'{description}\n\n{docs_link}'.strip(),
        'tags': [tag],
    }
    if len(parameters) > 0:
        result['parameters'] = parameters
    if body is not None:
        result['requestBody'] = body
    result['responses'] = _responses(operation)
    result['x-codeSamples'] = code_samples(operation)
    if len(operation.library_methods) > 0:
        result['x-library-methods'] = operation.library_methods
    if not operation.is_api:
        no_security: List[JSONSchema] = []
        result['servers'] = [{'url': operation.server}]
        result['security'] = no_security
    return result


def _content(media_type: str, schema: JSONSchema) -> JSONSchema:
    return {media_type: {'schema': schema}}


def _parameters(operation: Operation) -> List[JSONSchema]:
    path = [_parameter('path', camel_case(name), field) for name, field in operation.path_parameters.items()]
    query = [_parameter('query', name, _with_note(operation, name, field)) for name, field in operation.query.items()]
    return [*_headers(operation), *path, *query]


def _note(operation: Operation, key: str, description: str) -> str:
    """Описание обязательного поля, аргумент которого в библиотеке можно не задавать."""
    return f'{description} {_ALWAYS_SENT}'.strip() if operation.method.can_omit_argument(key) else description


def _with_note(operation: Operation, key: str, field: Field) -> Field:
    if not field.required:
        return field
    return dataclasses.replace(field, description=_note(operation, key, field.description))


def _json_body(operation: Operation, body: JSONSchema) -> JSONSchema:
    schema: JSONSchema = drop_empty_required(body)
    if 'required' not in schema:
        return schema
    properties: Dict[str, JSONSchema] = dict(schema['properties'])
    for key in schema['required']:
        description = _note(operation, key, properties[key].get('description', ''))
        if description != '':
            properties[key] = {**properties[key], 'description': description}
    return {**schema, 'properties': properties}


def _parameter(location: str, name: str, field: Field) -> JSONSchema:
    result: JSONSchema = {'name': name, 'in': location, 'required': field.required}
    if field.description != '':
        result['description'] = field.description
    if 'items' in field.schema:
        result.update({'style': 'form', 'explode': not field.is_joined})
    result['schema'] = field.schema
    return result


def _headers(operation: Operation) -> List[JSONSchema]:
    """Ссылки на общие заголовки, затем заголовки, которые метод добавил или заменил."""
    if not operation.is_api:
        return []

    common = library_headers()
    own = {name: value for name, value in operation.headers.items() if common.get(name) != value}
    result = [reference('parameters', name) for name in common if name not in own]
    for name, value in own.items():
        is_from_argument = operation.method.placeholders.find(value) is not None
        result.append(_header(name, None if is_from_argument else value))
    return result


def _header(name: str, example: Optional[str]) -> JSONSchema:
    result: JSONSchema = {
        'name': name,
        'in': 'header',
        'required': True,
        'description': facts.HEADER_DESCRIPTIONS[name],
        'schema': STRING,
    }
    if example is not None:
        result['example'] = example
    return result


def _body(operation: Operation) -> Optional[JSONSchema]:
    if operation.json_body is not None:
        media_type, schema = 'application/json', _json_body(operation, operation.json_body)
    elif operation.file_field is not None:
        media_type, schema = 'multipart/form-data', _file_form(operation.file_field)
    elif len(operation.form) > 0:
        media_type, schema = 'application/x-www-form-urlencoded', _form(operation)
    else:
        return None
    return {'required': '$ref' in schema or 'required' in schema, 'content': _content(media_type, schema)}


def _file_form(name: str) -> JSONSchema:
    file = {**STRING, 'contentMediaType': 'application/octet-stream', 'description': facts.KEY_DESCRIPTIONS[name]}
    return {'type': 'object', 'properties': {name: file}, 'required': [name]}


def _form(operation: Operation) -> JSONSchema:
    """Поля формы. Ключ, полученный из аргумента, означает произвольное имя поля."""
    result: JSONSchema = {'type': 'object'}
    properties: Dict[str, JSONSchema] = {}
    required: List[str] = []
    for key, form_field in operation.form.items():
        field = _with_note(operation, key, form_field)
        if operation.method.placeholders.find(key) is not None:
            result['additionalProperties'] = field.schema
            continue
        properties[key] = dict(field.schema)
        if field.description != '':
            properties[key]['description'] = field.description
        if field.required:
            required.append(key)

    if len(properties) > 0:
        result['properties'] = properties
    if len(required) > 0:
        result['required'] = required
    return result


def _responses(operation: Operation) -> JSONSchema:
    description = 'Успешный ответ.'
    if operation.result == ANY:
        description += ' Библиотека не использует его содержимое.'
    if operation.allow_empty:
        description += ' Тело может быть пустым.'

    schema, error = operation.result, 'OAuthError'
    if operation.is_api:
        properties = {'invocationInfo': reference('schemas', 'InvocationInfo'), 'result': operation.result}
        schema, error = {'type': 'object', 'properties': properties}, 'Error'
    return {
        '200': {'description': description, 'content': _content('application/json', schema)},
        'default': reference('responses', error),
    }
