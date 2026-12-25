"""Описание метода клиента."""

import inspect
from typing import Any, Callable, Dict, List, Optional

from openapi_generator import docstrings, facts
from openapi_generator.annotations import type_hints
from openapi_generator.placeholders import Placeholders

_IGNORED_ARGUMENTS = {'timeout'}


class Method:
    """Метод клиента: сигнатура, описания и заглушки аргументов."""

    def __init__(self, name: str, func: Callable[..., Any]) -> None:
        """Разбирает сигнатуру и docstring метода."""
        self.name = name
        self.func = func
        self.hints = type_hints(func)
        self.docs = docstrings.parse_section(func.__doc__, 'Args')
        self.known_values = docstrings.known_values(func.__doc__)
        self.placeholders = Placeholders()
        self.defaults: Dict[str, Any] = {
            name: parameter.default
            for name, parameter in inspect.signature(func).parameters.items()
            if parameter.kind not in (parameter.VAR_POSITIONAL, parameter.VAR_KEYWORD)
            and name not in _IGNORED_ARGUMENTS
        }

    @property
    def docs_url(self) -> str:
        """Ссылка на документацию метода синхронного клиента."""
        module = self.func.__module__.replace('._client_async.', '._client.')
        return f'{facts.DOCS_URL}/{module}/#{module}.{self.func.__qualname__}'

    @property
    def required(self) -> List[str]:
        """Аргументы без значения по умолчанию."""
        return [name for name, default in self.defaults.items() if default is inspect.Parameter.empty]

    def is_optional(self, argument: str) -> bool:
        """Есть ли у аргумента значение по умолчанию, отличное от None."""
        return self.defaults.get(argument) not in (inspect.Parameter.empty, None)

    def known_values_of(self, argument: str) -> List[str]:
        """Известные значения аргумента, перечисленные в docstring."""
        return self.known_values.get(argument.rstrip('_'), [])

    def can_omit_argument(self, key: str) -> bool:
        """Можно ли не задавать аргумент, который соответствует ключу запроса."""
        argument = self.argument_for(key)
        return argument is not None and self.defaults[argument] is None

    def argument_for(self, key: str) -> Optional[str]:
        """Аргумент, имя которого соответствует ключу запроса."""
        name = docstrings.snake_case(key)
        return next((argument for argument in self.defaults if argument.rstrip('_') == name), None)
