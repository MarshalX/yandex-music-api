"""Тексты и правила спецификации, которые дополняют код библиотеки."""

from typing import Dict, Optional, Tuple

import yandex_music
from openapi_generator.json_schema import INTEGER, STRING, JSONSchema

BASE_URL = 'https://api.music.yandex.net'
DOCS_URL = 'https://ym.marshal.dev'
GITHUB_URL = 'https://github.com/MarshalX/yandex-music-api'
AUTHOR_URL = 'https://github.com/MarshalX'

# Методы, которые не описывают отдельный эндпоинт, и причина.
SKIPPED_METHODS = {
    'init': 'повторяет account_status',
    'request': 'не метод API',
    'device_auth': 'объединяет request_device_code и poll_device_token',
    'ugc_upload_file': 'отправляет файл на адрес из ответа ugc_upload_url',
}

# Начало значения, без которого метод не примет аргумент.
ARGUMENT_PREFIXES = {('skeleton_block', 'source'): '/'}

# Модели, поля которых в JSON остаются в snake_case.
SNAKE_CASE_MODELS = {'DeviceCode', 'OAuthToken'}
# Поля, которые заполняет библиотека, а не API.
LIBRARY_ONLY_FIELDS = {('Like', 'type'), ('SearchResult', 'type')}
# Модели, которые хранят ответ без разбора.
RAW_MODELS = {'SkeletonUnknownBlock'}
# Модели с произвольными ключами и тип их значений. None означает любой тип.
OPEN_MODELS: Dict[str, Optional[type]] = {
    'ExperimentDetailValue': None,
    'Experiments': None,
    'ExperimentsDetails': yandex_music.ExperimentDetail,
}

# Параметры, которые библиотека вычисляет при отправке.
COMPUTED_VALUES: Dict[str, Tuple[JSONSchema, str]] = {
    'sign': (STRING, 'Подпись запроса, HMAC-SHA256 в Base64.'),
    'ts': (INTEGER, 'Unix-время подписи в секундах.'),
    'timeStamp': (INTEGER, 'Unix-время подписи в секундах.'),
}

# Поля результата, по которым метод определяет успех.
RESULT_FIELDS: Dict[str, JSONSchema] = {
    'revision': {**INTEGER, 'description': 'Номер новой ревизии.'},
}

# Описания ключей запроса, которых нет в docstring методов.
KEY_DESCRIPTIONS = {
    'allValuesRequired': 'Вернуть все значения раздела. Передаётся вместо `revision`, если ревизия неизвестна.',
    'clientNow': 'Текущие дата и время клиента в формате ISO 8601.',
    'clips': 'Клипы.',
    'grant_type': 'Способ получения токена.',
    'image': 'Файл обложки.',
    'isInteractive': 'Вызвано ли изменение действием пользователя.',
    'items': 'Элементы истории. Состав `itemId` зависит от `type`.',
    'likedAlbums': 'Понравившиеся альбомы.',
    'likedArtists': 'Понравившиеся исполнители.',
    'likedClips': 'Понравившиеся клипы.',
    'likedTracks': 'Понравившиеся треки.',
    'likedWaves': 'Понравившиеся волны.',
    'lyricViews': 'Просмотры текстов.',
    'op': 'Операция над плейлистом.',
    'presavedAlbums': 'Альбомы, сохранённые до выхода.',
    'revision': 'Известная ревизия.',
    'rich': 'Возвращать ли полные модели.',
    'seeds': 'Сиды волны.',
    'timestamp': 'Дата и время события в формате ISO 8601.',
    'types': 'Что вернуть после трека: `ad` или `shot`.',
    'waveContext': 'Волна, в которой играют треки.',
    'withTimestamps': 'Возвращать ли время отметки.',
}

HEADER_DESCRIPTIONS = {
    'Accept-Language': 'Язык ответа: `en`, `uz`, `uk`, `us`, `ru`, `kk`, `hy`.',
    'X-Yandex-Music-Client': 'Клиент и его версия. Библиотека отправляет заголовок в каждом запросе.',
    'X-Yandex-Music-Device': 'Описание устройства, которому принадлежит очередь.',
}

DESCRIPTION = f"""\
Неофициальное описание API Яндекс Музыки, сгенерированное автоматически из Python-библиотеки
**[yandex-music]({GITHUB_URL})**. Все методы ниже уже реализованы в библиотеке: синхронный
и асинхронный клиенты, типизированные модели ответов, [Ynison]({DOCS_URL}/ynison) и [сессии радио]({DOCS_URL}/radio).

```bash
pip install yandex-music
```

```python
from yandex_music import Client

client = Client('TOKEN').init()
track = client.users_likes_tracks()[0].fetch_track()
file_info = track.get_file_info(quality='hq', codecs=['mp3'])
file_info.download_info.download('track.mp3')
```

- [Документация библиотеки]({DOCS_URL})
- [Исходный код на GitHub]({GITHUB_URL})
- [Пакет на PyPI](https://pypi.org/project/yandex-music)
- [Telegram-чат сообщества](https://t.me/yandex_music_api)

## Как устроены ответы

Данные находятся в поле `result`. Некоторые эндпоинты возвращают их сразу в корне ответа, без `result`
и `invocationInfo`. Библиотека понимает оба варианта, поэтому в спецификации везде описан первый.

## Ограничения

Описание построено автоматически по коду библиотеки, поэтому возможны неточности:

- Имена полей ответов приведены к camelCase. Часть ключей API на самом деле в kebab-case, например `bar-below`.
- Обязательными отмечены поля, которые библиотека отправляет всегда. Исключение: поля с постоянным значением
  по умолчанию, оно указано в описании. Сервер может требовать не все обязательные поля.
- В `examples` перечислены известные значения. Сервер может принимать и возвращать другие.
- Необязательные поля ответов могут отсутствовать или быть равны `null`.
- Если библиотека не использует тело ответа, его схема не ограничена.
- В примерах кода `...` стоит вместо значений, которые нужно подставить.
- Если один эндпоинт используют несколько методов библиотеки, он описан один раз,
  а остальные методы перечислены в поле `x-library-methods`.
- Отправка запросов прямо со страницы отключена, для вызовов используйте библиотеку.

Нашли ошибку? Создайте [issue на GitHub]({GITHUB_URL}/issues).

Автор: [Ilya (Marshal)]({AUTHOR_URL}).

Если библиотека или это описание пригодились, поставьте звезду [репозиторию на GitHub]({GITHUB_URL}).
"""
