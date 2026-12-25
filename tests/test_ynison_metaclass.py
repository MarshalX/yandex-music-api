"""Публичные классы Ynison можно наследовать вместе с классами, у которых свой метакласс."""

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison import YnisonClient, YnisonClientAsync, YnisonPlayer, YnisonPlayerAsync


class WidgetMeta(type):
    """Метакласс, не связанный с :class:`abc.ABCMeta`, как у классов PyQt."""


class Widget(metaclass=WidgetMeta):
    """Класс графической библиотеки."""


@pytest.mark.parametrize('ynison_class', [YnisonClient, YnisonClientAsync, YnisonPlayer, YnisonPlayerAsync])
def test_inheritance_with_other_metaclass(ynison_class: type) -> None:
    combined = WidgetMeta('Combined', (Widget, ynison_class), {})

    assert type(ynison_class) is type
    assert issubclass(combined, ynison_class)
