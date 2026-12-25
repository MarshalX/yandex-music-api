"""Примеры вызова методов через библиотеку."""

import typing
from typing import Any, List

from openapi_generator.annotations import NONE_TYPE, SEQUENCES, union_options
from openapi_generator.json_schema import JSONSchema
from openapi_generator.method import Method

_LINE_LENGTH = 60
_SYNC = """\
# pip install yandex-music
from yandex_music import Client

client = Client('TOKEN').init()
client.{call}"""
_ASYNC = """\
# pip install yandex-music
from yandex_music import ClientAsync

client = await ClientAsync('TOKEN').init()
await client.{call}"""


def code_samples(method: Method, required: List[str], optional: List[str]) -> List[JSONSchema]:
    """Примеры для синхронного и асинхронного клиентов."""
    call = _call(method, required, optional)
    return [
        {'lang': 'python', 'label': 'yandex-music', 'source': _SYNC.format(call=call)},
        {'lang': 'python', 'label': 'yandex-music (async)', 'source': _ASYNC.format(call=call)},
    ]


def _is_string_list(type_: Any) -> bool:
    return typing.get_origin(type_) in SEQUENCES and str in typing.get_args(type_)


def _value(method: Method, argument: str) -> str:
    """Значение аргумента для примера: по умолчанию, известное из docstring или многоточие."""
    default = method.defaults[argument]
    if type(default) in (str, int, float, bool):
        return repr(default)

    options = union_options(method.hints[argument])
    known = method.known_values_of(argument)
    if len(known) > 0 and str in options:
        return repr(known[0])
    if len(known) > 0 and any(_is_string_list(option) for option in options):
        return repr(known[:1])
    return 'True' if set(options) <= {bool, NONE_TYPE} else '...'


def _call(method: Method, required: List[str], optional: List[str]) -> str:
    """Вызов метода: обязательные аргументы, затем необязательные."""
    values = {name: f'{name}={_value(method, name)}' for name in [*required, *optional]}
    line = f'{method.name}({", ".join(values.values())})'
    if len(optional) == 0 and len(line) <= _LINE_LENGTH:
        return line

    lines = [f'    {values[name]},' for name in required]
    if len(optional) > 0:
        lines.append('    # необязательные')
    lines += [f'    {values[name]},' for name in optional]
    return '\n'.join([f'{method.name}(', *lines, ')'])
