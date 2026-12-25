"""Операции над JSON Schema: объединение, уточнение и дополнение схем."""

from typing import Any, Dict, List

JSONSchema = Dict[str, Any]

ANY: JSONSchema = {}
NULL: JSONSchema = {'type': 'null'}
STRING: JSONSchema = {'type': 'string'}
DATE_TIME: JSONSchema = {'type': 'string', 'format': 'date-time'}
BOOLEAN: JSONSchema = {'type': 'boolean'}
INTEGER: JSONSchema = {'type': 'integer', 'format': 'int64'}
NUMBER: JSONSchema = {'type': 'number', 'format': 'double'}


def reference(section: str, name: str) -> JSONSchema:
    """Ссылка на компонент спецификации."""
    return {'$ref': f'#/components/{section}/{name}'}


def nullable(schema: JSONSchema) -> JSONSchema:
    """Схема, которая дополнительно допускает null."""
    return ANY if schema == ANY else merge(schema, NULL)


def merge(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Схема, которой соответствуют значения обеих схем."""
    if left == right:
        return left
    if ANY in (left, right):
        return ANY
    if 'anyOf' in left or 'anyOf' in right:
        return _merge_options(left, right)
    if _are_both('object', left, right) and 'properties' in left and 'properties' in right:
        return {'anyOf': [left, right]} if _have_different_kinds(left, right) else _merge_objects(left, right)
    if _are_both('array', left, right):
        return {**left, 'items': merge(left['items'], right['items'])}
    if _are_both('string', left, right):
        return _merge_strings(left, right)
    if _is_plain(left) and _is_plain(right):
        return _merge_primitives(left, right)
    return {'anyOf': [left, right]}


def _are_both(type_: str, left: JSONSchema, right: JSONSchema) -> bool:
    return left.get('type') == right.get('type') == type_


def _have_different_kinds(left: JSONSchema, right: JSONSchema) -> bool:
    """Различаются ли объекты постоянным строковым полем, например `op` или `type`."""
    return any(
        'const' in schema and 'const' in right['properties'].get(key, {}) and schema != right['properties'][key]
        for key, schema in left['properties'].items()
    )


def _merge_objects(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Объединение объектов: обязательны только общие обязательные поля."""
    properties: Dict[str, JSONSchema] = dict(left['properties'])
    for key, schema in right['properties'].items():
        properties[key] = _merge_described(properties[key], schema) if key in properties else schema

    result: JSONSchema = {**left, 'properties': properties}
    required = [key for key in left.get('required', []) if key in right.get('required', [])]
    _ = result.pop('required', None)
    if len(required) > 0:
        result['required'] = required
    return result


def _merge_described(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Объединение схем с сохранением первого описания."""
    description = left.get('description', right.get('description'))
    schemas = [{key: value for key, value in schema.items() if key != 'description'} for schema in (left, right)]
    result = merge(*schemas)
    return result if description is None else {**result, 'description': description}


def _merge_options(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Добавление вариантов в `anyOf`: совместимые варианты сливаются, null остаётся последним."""
    options: List[JSONSchema] = list(left['anyOf']) if 'anyOf' in left else [left]
    for option in right.get('anyOf', [right]):
        index = next((i for i, known in enumerate(options) if 'anyOf' not in merge(known, option)), None)
        if index is None:
            options.append(option)
        else:
            options[index] = merge(options[index], option)
    if NULL in options:
        options.remove(NULL)
        options.append(NULL)
    rest = {key: value for key, value in left.items() if key != 'anyOf'}
    return {**rest, 'anyOf': options}


def _merge_strings(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Объединение строк: постоянные значения становятся перечислением, различия отбрасываются."""
    known, new = _constants(left), _constants(right)
    if len(known) > 0 and len(new) > 0:
        return {'type': 'string', 'enum': [*known, *(value for value in new if value not in known)]}

    result = {key: value for key, value in left.items() if right.get(key) == value}
    if 'contentSchema' in left and 'contentSchema' in right:
        result['contentSchema'] = merge(left['contentSchema'], right['contentSchema'])
    return result


def _constants(schema: JSONSchema) -> List[str]:
    """Значения, которыми ограничена строка."""
    return [schema['const']] if 'const' in schema else schema.get('enum', [])


def _is_plain(schema: JSONSchema) -> bool:
    """Описана ли схема только типом, без полей и постоянных значений."""
    return 'type' in schema and 'properties' not in schema and len(_constants(schema)) == 0


def _merge_primitives(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Объединение простых типов в список `type`. Целое число входит в `number`."""
    types: List[str] = []
    for schema in (left, right):
        names = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        types.extend(name for name in names if name not in types)
    if 'number' in types and 'integer' in types:
        types.remove('integer')
    has_container = 'array' in types or 'object' in types
    if has_container and len(set(types) - {'null'}) > 1:
        return {'anyOf': [left, right]}

    result = {**left, **right, 'type': types if len(types) > 1 else types[0]}
    formats = {schema['format'] for schema in (left, right) if 'format' in schema}
    if len(formats) > 1 or 'string' in types:
        _ = result.pop('format', None)
        if types[0] == 'number' and len(types) == 1:
            result['format'] = 'double'
    return result


def with_examples(schema: JSONSchema, values: List[Any]) -> JSONSchema:
    """Добавление известных значений к строке или к элементам массива строк."""
    if len(values) == 0:
        return schema
    if 'items' in schema:
        return {**schema, 'items': with_examples(schema['items'], values)}

    types = schema['type'] if isinstance(schema.get('type'), list) else [schema.get('type')]
    if 'string' not in types or len(_constants(schema)) > 0:
        return schema
    return {**schema, 'examples': values}


def merge_text(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Объединение схем текстовых значений.

    В URL и форме типы неразличимы, поэтому одиночное значение считается массивом
    из одного элемента, а число рядом со строкой строкой.
    """
    if 'items' in right and 'items' not in left:
        left, right = right, left
    if 'items' in left:
        return {**left, 'items': merge_text(left['items'], right.get('items', right))}

    merged = merge(left, right)
    types = merged.get('type')
    return STRING if isinstance(types, list) and 'string' in types else merged


def merge_contents(left: JSONSchema, right: JSONSchema) -> JSONSchema:
    """Добавление к строке значений и схемы JSON, которые передают в ней другие методы того же эндпоинта."""
    if 'contentSchema' not in right:
        return merge(left, right) if 'const' in left else left
    if 'contentSchema' in left:
        return {**left, 'contentSchema': merge(left['contentSchema'], right['contentSchema'])}
    return {**left, **right}


def apply_omitted(schema: JSONSchema, omitted: JSONSchema) -> JSONSchema:
    """Уточнение схемы по запросу без части аргументов.

    Поля, которых в нём нет, необязательны. Поля, которые есть только в нём, добавляются.
    """
    if omitted.get('type') == 'null':
        return nullable(schema)
    if 'items' in schema and 'items' in omitted:
        return {**schema, 'items': apply_omitted(schema['items'], omitted['items'])}
    if 'properties' not in schema or 'properties' not in omitted:
        return schema

    known, found = schema['properties'], omitted['properties']
    properties: Dict[str, JSONSchema] = {**found, **known}
    for key in known:
        if key in found:
            properties[key] = apply_omitted(known[key], found[key])
    required = [key for key in schema.get('required', []) if key in omitted.get('required', [])]
    return {**schema, 'properties': properties, 'required': required}


def drop_empty_required(schema: Any) -> Any:
    """Удаление пустых списков обязательных полей."""
    if isinstance(schema, dict):
        return {key: drop_empty_required(value) for key, value in schema.items() if (key, value) != ('required', [])}
    if isinstance(schema, list):
        return [drop_empty_required(item) for item in schema]
    return schema
