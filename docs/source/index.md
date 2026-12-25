---
description: "Неофициальная Python-библиотека для API Яндекс Музыки: треки и lossless, плейлисты, поиск, «Моя волна», свой плеер в списке устройств. Синхронный и асинхронный клиент, 297 методов."
seo_title: "Yandex Music API: Python-библиотека для Яндекс Музыки"
---

# Yandex Music API

<img src="_static/img/logo.png" alt="Логотип Yandex Music API" class="home-logo" width="180" height="180">

**Неофициальная Python-библиотека для API Яндекс Музыки.**

Каталог, коллекция, плейлисты, поиск, радио и загрузка треков из Python. Синхронный и асинхронный клиент, типизированные модели и [Ynison](ynison.md): ваша программа видит, что играет на телефоне, управляет воспроизведением и сама становится плеером в списке устройств.

```bash
pip install -U yandex-music
```

::::{tab-set}

:::{tab-item} Синхронно
:sync: sync

```python
from yandex_music import Client

client = Client('token').init()

track = client.users_likes_tracks()[0].fetch_track()
print(', '.join(track.artists_name()), '-', track.title)

info = track.get_file_info(quality='hq', codecs=['mp3'])
info.download_info.download('track.mp3')
```
:::

:::{tab-item} Асинхронно
:sync: async

```python
import asyncio
from yandex_music import ClientAsync


async def main():
    client = await ClientAsync('token').init()

    likes = await client.users_likes_tracks()
    track = await likes[0].fetch_track_async()
    print(', '.join(track.artists_name()), '-', track.title)

    info = await track.get_file_info_async(quality='hq', codecs=['mp3'])
    await info.download_info.download_async('track.mp3')


asyncio.run(main())
```
:::

:::{tab-item} Пульт
:sync: ynison

```python
from yandex_music.ynison import YnisonClient

with YnisonClient('token').session() as player:
    print(player.playback_state.current_item)
    player.next_track()
```
:::

::::

Где взять `token`, рассказано на странице [Получение токена](token.md).

:::{note}
Библиотека не связана с Яндексом и не поддерживается им. API может измениться без предупреждения.
:::

## Возможности

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} {octicon}`download;1em;sd-mr-1` Треки и lossless
:link: tracks
:link-type: doc

FLAC, AAC и MP3, загрузка целиком или потоком с любого места, обложки и тексты с таймкодами.
:::

:::{grid-item-card} {octicon}`broadcast;1em;sd-mr-1` Моя волна
:link: radio
:link-type: doc

Бесконечные рекомендации с обратной связью, волны по настроению, комнаты и генеративная музыка.
:::

:::{grid-item-card} {octicon}`device-mobile;1em;sd-mr-1` Пульт и свой плеер
:link: ynison
:link-type: doc

Текущий трек со всех устройств, управление ими и собственное устройство в приложении Яндекс Музыки.
:::

:::{grid-item-card} {octicon}`list-unordered;1em;sd-mr-1` Коллекция и плейлисты
:link: cookbook
:link-type: doc

Лайки, создание и правка плейлистов, история, загрузка своих треков и обложек.
:::

:::{grid-item-card} {octicon}`code-square;1em;sd-mr-1` Типизированные модели
:link: models
:link-type: doc

Каждый ответ API это dataclass с описанием полей. Сокращения вызывают нужный метод прямо у объекта.
:::

:::{grid-item-card} {octicon}`book;1em;sd-mr-1` Справочник HTTP API
:link: https://ym.marshal.dev/api/

297 методов в формате OpenAPI: параметры, схемы ответов и примеры для любого языка.
:::

::::

## С чего начать

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} {octicon}`rocket;1em;sd-mr-1` Быстрый старт
:link: readme
:link-type: doc

Установка, первый запрос и асинхронный клиент.
:::

:::{grid-item-card} {octicon}`key;1em;sd-mr-1` Получение токена
:link: token
:link-type: doc

Вход по коду прямо из библиотеки и другие способы.
:::

:::{grid-item-card} {octicon}`checklist;1em;sd-mr-1` Рецепты
:link: cookbook
:link-type: doc

Короткие решения частых задач: скопируйте и запустите.
:::

:::{grid-item-card} {octicon}`file-code;1em;sd-mr-1` Примеры
:link: examples
:link-type: doc

Готовые программы: радио в консоли, пульт, плеер на mpv.
:::

:::{grid-item-card} {octicon}`gear;1em;sd-mr-1` Настройка клиента
:link: configuration
:link-type: doc

Прокси, таймауты, ошибки, логирование и выбор JSON библиотеки.
:::

:::{grid-item-card} {octicon}`dependabot;1em;sd-mr-1` Для ИИ-агентов
:link: agents
:link-type: doc

`llms.txt`, Markdown-копия каждой страницы и спецификация OpenAPI.
:::

::::

## Сообщество

Вопросы задают в [Telegram-чате](https://t.me/yandex_music_api) и в [обсуждениях на GitHub](https://github.com/MarshalX/yandex-music-api/discussions). Об ошибке можно сообщить в [issues](https://github.com/MarshalX/yandex-music-api/issues).

```{toctree}
:hidden:
:caption: 🚀 Начало

readme
token
cookbook
examples
```

```{toctree}
:hidden:
:caption: 📖 Руководства

tracks
radio
ynison
configuration
agents
```

```{toctree}
:hidden:
:caption: 🎛 Справочник

client
client_async
models
yandex_music.exceptions
yandex_music.utils
yandex_music.base
glossary
HTTP API (OpenAPI) <https://ym.marshal.dev/api/>
```

```{toctree}
:hidden:
:caption: 🛠 Разработка

changes
contributing
code_of_conduct
security
licence
```

```{toctree}
:hidden:
:caption: 🔗 Ссылки проекта

GitHub <https://github.com/MarshalX/yandex-music-api>
PyPI <https://pypi.org/project/yandex-music>
Автор <https://github.com/MarshalX>
Telegram чат <https://t.me/yandex_music_api>
```
