import asyncio
from unittest.mock import AsyncMock, MagicMock

from yandex_music import ClientAsync


def test_landing_sends_only_blocks() -> None:
    get = AsyncMock(return_value={})
    client = ClientAsync()
    client._request = MagicMock(get=get)

    _ = asyncio.run(client.landing(['chart', 'mixes']))

    get.assert_awaited_once_with('https://api.music.yandex.net/landing3', {'blocks': ['chart', 'mixes']})
