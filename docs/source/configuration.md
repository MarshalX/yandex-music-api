---
description: "Настройка клиента yandex-music: прокси, таймауты, обработка ошибок, язык ответов, логирование, выбор JSON библиотеки и отчёты о расхождениях с API."
seo_title: "Настройка клиента Яндекс Музыки: прокси, таймауты, ошибки"
---

# Настройка клиента

## Прокси

::::{tab-set}

:::{tab-item} Синхронно
:sync: sync

```python
from yandex_music import Client
from yandex_music.utils.request import Request

request = Request(proxy_url='socks5://user:password@host:port')
client = Client('token', request=request).init()
```

Подходят прокси HTTP, HTTPS и SOCKS5.
:::

:::{tab-item} Асинхронно
:sync: async

```python
from yandex_music import ClientAsync
from yandex_music.utils.request_async import Request

request = Request(proxy_url='http://user:password@host:port')
client = await ClientAsync('token', request=request).init()
```

SOCKS5 в асинхронном клиенте не поддерживается.
:::

::::

## Таймауты

Время ожидания задаётся в секундах для всего клиента:

```python
from yandex_music import Client
from yandex_music.utils.request import Request

client = Client('token', request=Request(timeout=30)).init()
```

У методов загрузки есть свой параметр: `info.download_info.download('track.mp3', timeout=60)`.

## Ошибки

Все исключения библиотеки наследуются от {class}`~yandex_music.exceptions.YandexMusicError`:

```python
from yandex_music.exceptions import NetworkError, NotFoundError, TimedOutError, UnauthorizedError

try:
    lyrics = client.tracks_lyrics('33311009')
except NotFoundError:
    print('У трека нет текста')
except UnauthorizedError:
    print('Токен не подходит')
except TimedOutError:
    print('Сервер не ответил вовремя')
except NetworkError as error:
    print('Ошибка сети или API:', error)
```

`NotFoundError` и `TimedOutError` это частные случаи `NetworkError`, поэтому ловите их раньше. Весь список на странице {doc}`yandex_music.exceptions`.

## Язык ответов

```python
client = Client('token', language='en').init()
```

По умолчанию `ru`.

## Логирование

Библиотека пишет в стандартный `logging`:

```python
import logging

logging.basicConfig(level=logging.INFO)
logging.getLogger('yandex_music').setLevel(logging.DEBUG)
```

## JSON библиотека

Используется самая быстрая из установленных: `orjson`, `pydantic-core`, `ujson` или стандартный `json`. Достаточно поставить нужный экстра:

```bash
pip install -U 'yandex-music[orjson]'
```

Как выбрать библиотеку явно или подключить свою, описано в {doc}`yandex_music.utils.json_backend`.

## Расхождения с API

Ответы API меняются. Если обязательного поля модели нет, библиотека не падает: поле получает `None`, а в лог один раз пишется предупреждение со ссылкой на готовый issue. Отправьте его, это помогает быстрее обновлять модели.

| Параметр клиента | Что делает |
|------------------|------------|
| `report_unknown_fields=True` | Сообщает и о новых полях, которых нет в моделях, вместе с их структурой без значений |
| `strict=True` | Выбрасывает {class}`~yandex_music.exceptions.SchemaMismatchError` вместо предупреждения. Подходит для тестов |
| `on_schema_mismatch=функция` | Передаёт отчёт в вашу функцию вместо лога, например для Sentry |

```python
from yandex_music import Client


def handle(mismatch):
    print(mismatch.describe())
    print(mismatch.issue_url())


client = Client('token', report_unknown_fields=True, on_schema_mismatch=handle).init()
```

Подробнее: {doc}`yandex_music.utils.schema_mismatch`.
