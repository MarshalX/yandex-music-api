---
description: "Как начать работать с API Яндекс Музыки на Python: установка yandex-music, авторизация, первый запрос, загрузка трека, асинхронный клиент ClientAsync."
seo_title: "Быстрый старт: API Яндекс Музыки на Python"
---

# Быстрый старт

## Установка

Нужен Python 3.8 или новее.

```bash
pip install -U yandex-music
```

Дополнительные возможности ставятся экстрами. Их можно сочетать: `pip install -U 'yandex-music[async,ynison]'`.

| Экстра | Что даёт |
|--------|----------|
| `async` | Асинхронный клиент `ClientAsync` |
| `ynison` | [Ynison](ynison.md): пульт и свой плеер |
| `crypto` | Расшифровка файлов, полученных со способом доставки `encraw` |
| `orjson`, `pydantic-core`, `ujson` | [Более быстрая обработка JSON](configuration.md#json-библиотека) |

## Первый запрос

Каталог доступен и без авторизации:

```python
from yandex_music import Client

client = Client().init()

track = client.tracks('10994777')[0]
print(', '.join(track.artists_name()), '-', track.title)
```

`init()` запрашивает данные аккаунта, их используют остальные методы. Вызывайте его сразу после создания клиента.

Без токена целиком трек не загрузить: доступны только первые 30 секунд.

## Авторизация

Лайки, плейлисты, рекомендации и полные треки требуют токен. Библиотека получает его сама:

```python
from yandex_music import Client


def on_code(code):
    print(f'Откройте {code.verification_url} и введите код: {code.user_code}')


client = Client()
token = client.device_auth(on_code=on_code)
client.init()

print(token.access_token)
```

Сохраните `access_token` и дальше передавайте его в конструктор:

```python
client = Client('token').init()
print(client.me.account.login)
```

Другие способы описаны на странице [Получение токена](token.md).

:::{warning}
Токен даёт доступ к аккаунту. Храните его в переменной окружения или в хранилище секретов, не в коде.
:::

## Работа с объектами

Методы клиента возвращают [модели](models.md): обычные dataclass-объекты с описанными полями. Многие методы доступны прямо у них:

```python
likes = client.users_likes_tracks()  # краткие записи: номера трека и альбома
track = likes[0].fetch_track()  # полная информация о треке

print(track.title, track.duration_ms)
info = track.get_file_info(quality='hq', codecs=['mp3'])
info.download_info.download('track.mp3')
track.download_cover('cover.jpg', size='400x400')
```

Качество, кодеки и потоковая загрузка описаны на странице [Загрузка треков](tracks.md).

Трек задаётся номером (`10994777`) или номером вместе с альбомом (`10994777:1193829`). Оба числа видны в адресе: `music.yandex.ru/album/1193829/track/10994777`.

## Асинхронный клиент

{class}`~yandex_music.ClientAsync` повторяет {class}`~yandex_music.Client`: те же методы, но с `await`. У сокращений моделей добавляется суффикс `_async`.

```python
import asyncio
from yandex_music import ClientAsync


async def main():
    client = await ClientAsync('token').init()

    likes = await client.users_likes_tracks()
    track = await likes[0].fetch_track_async()
    info = await track.get_file_info_async(quality='hq', codecs=['mp3'])
    await info.download_info.download_async('track.mp3')


asyncio.run(main())
```

:::{tip}
`fetch_track()` и `get_file_info()` без суффикса работают только с синхронным клиентом. С `ClientAsync` нужны `fetch_track_async()` и `get_file_info_async()`.
:::

## Что дальше

- [Рецепты](cookbook.md): поиск, плейлисты, тексты, история, загрузка своих треков.
- [Треки](tracks.md): lossless, потоковая загрузка и ссылки для плеера.
- [Радио](radio.md): «Моя волна» и другие рекомендации.
- [Ynison](ynison.md): что играет сейчас, пульт и свой плеер.
- [Настройка клиента](configuration.md): прокси, ошибки, логирование.
