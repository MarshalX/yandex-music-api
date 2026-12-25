<p align="center">
  <a href="https://ym.marshal.dev/">
    <img src="https://raw.githubusercontent.com/MarshalX/yandex-music-api/main/docs/source/_static/img/logo.png" alt="Логотип Yandex Music API" width="160" height="160">
  </a>
</p>

<h1 align="center">Yandex Music API</h1>

<p align="center">
  <b>Неофициальная Python-библиотека для API Яндекс Музыки</b><br>
  Треки и lossless, плейлисты, поиск, «Моя волна», пульт и свой плеер в списке устройств
</p>

<p align="center">
  <a href="https://pypi.org/project/yandex-music/"><img src="https://img.shields.io/pypi/v/yandex-music" alt="Версия на PyPI"></a>
  <a href="https://pypi.org/project/yandex-music/"><img src="https://img.shields.io/pypi/pyversions/yandex-music" alt="Версии Python"></a>
  <a href="https://pypi.org/project/yandex-music/"><img src="https://img.shields.io/pypi/dm/yandex-music" alt="Загрузок в месяц"></a>
  <a href="https://github.com/MarshalX/yandex-music-api/blob/main/LICENSE"><img src="https://img.shields.io/pypi/l/yandex-music" alt="Лицензия"></a>
</p>

<p align="center">
  <a href="https://ym.marshal.dev/">Документация</a> ·
  <a href="https://ym.marshal.dev/readme/">Быстрый старт</a> ·
  <a href="https://ym.marshal.dev/cookbook/">Рецепты</a> ·
  <a href="https://ym.marshal.dev/api/">HTTP API</a> ·
  <a href="https://t.me/yandex_music_api">Telegram-чат</a>
</p>

> Делаю то, что по определённым причинам не сделала компания Yandex.

```bash
pip install -U yandex-music
```

```python
from yandex_music import Client

client = Client('token').init()

track = client.users_likes_tracks()[0].fetch_track()
print(', '.join(track.artists_name()), '-', track.title)

info = track.get_file_info(quality='hq', codecs=['mp3'])
info.download_info.download('track.mp3')
```

Нужен Python 3.8 или новее. Токен библиотека [получает сама](#авторизация).

## Возможности

- 🎧 **Треки.** Lossless, AAC и MP3, загрузка целиком или [потоком с любого места](https://ym.marshal.dev/tracks/), обложки, тексты с таймкодами.
- 📻 **«Моя волна».** [Сессии радио](https://ym.marshal.dev/radio/) с обратной связью, волны по жанру и настроению, коллекция волн, комнаты, генеративная музыка.
- 📡 **Ynison.** [Протокол](https://ym.marshal.dev/ynison/), по которому приложения синхронизируют плеер: что играет сейчас, пауза, громкость, очередь и собственный плеер в списке устройств.
- 💛 **Коллекция.** Лайки, плейлисты, история, загрузка своих треков и обложек.
- 🎙 **Каталог.** Поиск, исполнители, альбомы, чарты, подкасты, книги и концерты.
- ⚡ **Синхронно и асинхронно.** `Client` и `ClientAsync` с одинаковыми методами.
- 🧩 **Типизированные модели.** Ответы API это dataclass с описанными полями и методами: `track.get_file_info()`, `album.with_tracks()`, `playlist.insert_track()`.
- 📖 **Описание HTTP API.** 297 методов в формате [OpenAPI](https://ym.marshal.dev/api/) для любого языка.
- 🤖 **Документация для ИИ-агентов.** [`llms.txt`](https://ym.marshal.dev/agents/) и Markdown-копия каждой страницы.

## Авторизация

Поиск и каталог работают без токена. Для лайков, плейлистов, рекомендаций и полных треков нужен вход:

```python
from yandex_music import Client


def on_code(code):
    print(f'Откройте {code.verification_url} и введите код: {code.user_code}')


client = Client()
token = client.device_auth(on_code=on_code)
client.init()

print(token.access_token)
```

Сохраните `access_token` и передавайте его в `Client(...)`. Библиотека не хранит токен и не обновляет его. Другие способы описаны [в документации](https://ym.marshal.dev/token/).

## Примеры

### Асинхронный клиент

```bash
pip install -U 'yandex-music[async]'
```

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

У методов самих объектов в асинхронном коде суффикс `_async`.

### Что играет сейчас и пульт

```bash
pip install -U 'yandex-music[ynison]'
```

```python
from yandex_music.ynison import YnisonClient

with YnisonClient('token').session() as player:
    track = player.current_playable
    print(track.title if track else 'Ничего не играет')

    player.next_track()
    player.set_volume(0.5)
```

### «Моя волна»

```python
session = client.rotor_session_new(['user:onyourwave'])

for item in session.sequence:
    print(', '.join(item.track.artists_name()), '-', item.track.title)
```

### Поток без ожидания всего файла

```python
info = client.tracks_file_info('33311009', quality='lossless')

for chunk in info.download_info.stream():
    ...  # передайте данные плееру
```

Готовые программы лежат в папке [examples](https://github.com/MarshalX/yandex-music-api/tree/main/examples): радио в консоли, пульт Ynison, плеер на mpv и другие. Короткие решения частых задач собраны в [рецептах](https://ym.marshal.dev/cookbook/).

## Дополнительные зависимости

| Установка | Что даёт |
|-----------|----------|
| `yandex-music[async]` | Асинхронный клиент `ClientAsync` |
| `yandex-music[ynison]` | Ynison: пульт и свой плеер |
| `yandex-music[crypto]` | Расшифровка файлов, полученных со способом доставки `encraw` |
| `yandex-music[orjson]` | Быстрая обработка JSON. Есть также `pydantic-core` и `ujson` |

Экстры сочетаются: `pip install -U 'yandex-music[async,ynison]'`.

## Документация

| Раздел | О чём |
|--------|-------|
| [Быстрый старт](https://ym.marshal.dev/readme/) | Установка, первый запрос, авторизация |
| [Загрузка треков](https://ym.marshal.dev/tracks/) | Качество, кодеки, поток, ссылки для плеера |
| [Радио](https://ym.marshal.dev/radio/) | Волны, сессии, обратная связь, комнаты |
| [Ynison](https://ym.marshal.dev/ynison/) | Состояние плеера, управление, свой плеер |
| [Настройка клиента](https://ym.marshal.dev/configuration/) | Прокси, таймауты, ошибки, логирование |
| [Методы клиента](https://ym.marshal.dev/client/) и [модели](https://ym.marshal.dev/models/) | Полный справочник |
| [HTTP API](https://ym.marshal.dev/api/) | Спецификация [openapi.json](https://ym.marshal.dev/api/openapi.json) для Postman, Insomnia и генерации клиентов |
| [Для ИИ-агентов](https://ym.marshal.dev/agents/) | `llms.txt` и инструкция для проекта |

## Помощь и участие

- Вопросы: [Telegram-чат](https://t.me/yandex_music_api) и [обсуждения](https://github.com/MarshalX/yandex-music-api/discussions).
- Ошибки: [создайте issue](https://github.com/MarshalX/yandex-music-api/issues/new?assignees=MarshalX&labels=bug&template=bug-report.md&title=).
- Если библиотека предупредила о расхождении с API, откройте ссылку из предупреждения: issue уже заполнен.
- Хотите помочь с кодом, начните с [CONTRIBUTING.md](https://github.com/MarshalX/yandex-music-api/blob/main/CONTRIBUTING.md).
- Что изменилось в новых версиях: [CHANGES.md](https://github.com/MarshalX/yandex-music-api/blob/main/CHANGES.md).

## Реализации на других языках

- [C#](https://github.com/K1llMan/Yandex.Music.Api)
- [PHP](https://github.com/LuckyWins/yandex-music-api)
- [TypeScript](https://github.com/acherkashin/yandex-music-open-api) и [спецификация OpenAPI](https://github.com/acherkashin/yandex-music-open-api/blob/main/src/yandex-music.yaml)
- [JavaScript](https://github.com/kontsevoye/ym-api)

## Лицензия

[LGPL-3.0](https://github.com/MarshalX/yandex-music-api/blob/main/LICENSE). Изменённую библиотеку можно распространять только на условиях LGPL-3. На приложения, которые её просто используют, это требование не распространяется.

Проект не связан с Яндексом и не поддерживается им. Названия и товарные знаки принадлежат их владельцам.
