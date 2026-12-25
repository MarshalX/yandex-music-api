---
orphan: true
nosearch: true
---

# Yandex Music API

> Неофициальная Python-библиотека для API Яндекс Музыки: каталог, коллекция, плейлисты, поиск, радио, загрузка треков и протокол Ynison (текущий трек, пульт, свой плеер). Unofficial Python library for the Yandex Music API, sync and asyncio.

- Установка: `pip install yandex-music`, импорт `yandex_music`. Экстры: `async` (ClientAsync), `ynison`, `crypto`, `orjson`. Python 3.8 и новее.
- Синхронный клиент: `client = Client(token).init()`. Асинхронный: `client = await ClientAsync(token).init()`, методы те же, но с `await`.
- У методов самих моделей в асинхронном коде суффикс `_async`: `await track.get_file_info_async()`.
- Файл трека получайте через `track.get_file_info(quality='hq', codecs=['mp3']).download_info.download(path)`. Методы `track.download()` и `get_download_info()` работают через старый интерфейс API и могут вернуть заглушку вместо трека.
- Методы возвращают dataclass-модели с полями в snake_case. Поле, которого нет в ответе, равно `None`.
- Токен выдаёт `client.device_auth(on_code=...)`. Без токена доступны каталог и первые 30 секунд трека.
- Трек задаётся номером `'33311009'` или номером с альбомом `'33311009:5568718'`. Плейлист задаётся `kind` и владельцем.
- Для радио используйте сессии `rotor_session_*`. Методы `rotor_station_tracks` и `rotor_station_feedback` устарели.
- Текущий трек, управление и свой плеер это `yandex_music.ynison`, а не `queues_list`.
- Ошибки наследуются от `yandex_music.exceptions.YandexMusicError`.

## Начало

- {doc}`Быстрый старт <readme>`: установка, первый запрос, авторизация, асинхронный клиент.
- {doc}`Получение токена <token>`: OAuth Device Flow и другие способы.
- {doc}`Рецепты <cookbook>`: поиск, плейлисты, лайки, тексты, история, загрузка своих треков.

## Руководства

- {doc}`Загрузка треков <tracks>`: MP3, AAC, lossless, поток, ссылки для плеера, тексты.
- {doc}`Радио <radio>`: «Моя волна», сиды, сессии, обратная связь, комнаты, волна в своём плеере.
- {doc}`Ynison <ynison>`: состояние плеера, пульт, свой плеер, очереди, отчёты, ошибки.
- {doc}`Настройка клиента <configuration>`: прокси, таймауты, ошибки, логирование, JSON библиотека.

## Справочник

- [openapi.json](https://ym.marshal.dev/api/openapi.json): все методы HTTP API и схемы ответов.
- {doc}`Client <client>`: все методы синхронного клиента по группам.
- {doc}`ClientAsync <client_async>`: все методы асинхронного клиента.
- {doc}`Модели <models>`: типы ответов по разделам.
- {doc}`Track <yandex_music.track.track>`, {doc}`Album <yandex_music.album.album>`, {doc}`Artist <yandex_music.artist.artist>`, {doc}`Playlist <yandex_music.playlist.playlist>`: основные модели и их методы.
- {doc}`FileDownloadInfo <yandex_music.track.file_download_info>`: `download`, `stream`, `get_size`.
- {doc}`YnisonClient <yandex_music.ynison.client>` и {doc}`YnisonPlayer <yandex_music.ynison.player>`: пульт и плеер.
- {doc}`Исключения <yandex_music.exceptions>`.

## Примеры

- {doc}`Радио «Моя волна» <examples.wave_radio>`: консольное радио с обратной связью.
- {doc}`Плеер Ynison <examples.ynison_player>`: устройство Яндекс Музыки на mpv.
- {doc}`Пульт Ynison <examples.ynison_remote>`: управление активным устройством.
- {doc}`Поиск <examples.search>`: разбор результатов поиска.

## Optional

- [llms-full.txt](https://ym.marshal.dev/llms-full.txt): вся документация одним файлом, очень большой.
- {doc}`Глоссарий <glossary>`: термины API.
- {doc}`Список изменений <changes>`: что появилось в каждой версии.
