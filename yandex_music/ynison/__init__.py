"""Ynison: протокол реального состояния плеера Яндекс Музыки.

Подпакет требует дополнительных зависимостей `[ynison]` (betterproto, websockets)
и не импортируется основным пакетом :mod:`yandex_music`. Пользователи, которым
Ynison не нужен, могут не устанавливать эти зависимости.
"""

from typing import List

_missing_ynison_deps: List[str] = []
try:
    import betterproto  # noqa: F401
except ImportError:
    _missing_ynison_deps.append('betterproto')
try:
    import websockets.asyncio.client
    import websockets.sync.client  # noqa: F401
except ImportError:
    _missing_ynison_deps.append('websockets>=13.1')

if len(_missing_ynison_deps) > 0:
    raise ImportError(
        'Для работы Ynison нужны дополнительные зависимости: '
        f'{", ".join(_missing_ynison_deps)}. '
        "Установите их командой: pip install -U 'yandex-music[ynison]'"
    )

del _missing_ynison_deps

from yandex_music.ynison import messages, models, playback, simple, simple_async, utils  # noqa: E402
from yandex_music.ynison.client import YnisonClient  # noqa: E402
from yandex_music.ynison.client_async import YnisonClientAsync  # noqa: E402
from yandex_music.ynison.models import YnisonState  # noqa: E402
from yandex_music.ynison.play_reporter import PlayReporter  # noqa: E402
from yandex_music.ynison.play_reporter_async import PlayReporterAsync  # noqa: E402
from yandex_music.ynison.player import YnisonPlayer  # noqa: E402
from yandex_music.ynison.player_async import YnisonPlayerAsync  # noqa: E402
from yandex_music.ynison.queue_builder import QueueBuilder  # noqa: E402
from yandex_music.ynison.queue_builder_async import QueueBuilderAsync  # noqa: E402
from yandex_music.ynison.recorder import FrameRecorder  # noqa: E402
from yandex_music.ynison.wave_queue_source import WaveQueueSource  # noqa: E402
from yandex_music.ynison.wave_queue_source_async import WaveQueueSourceAsync  # noqa: E402

__all__ = [
    'FrameRecorder',
    'PlayReporter',
    'PlayReporterAsync',
    'QueueBuilder',
    'QueueBuilderAsync',
    'WaveQueueSource',
    'WaveQueueSourceAsync',
    'YnisonClient',
    'YnisonClientAsync',
    'YnisonPlayer',
    'YnisonPlayerAsync',
    'YnisonState',
    'messages',
    'models',
    'playback',
    'simple',
    'simple_async',
    'utils',
]
