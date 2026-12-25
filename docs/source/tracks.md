---
description: "Как скачать трек из Яндекс Музыки на Python: lossless FLAC, AAC и MP3, потоковая загрузка с любого места, прямые ссылки для плеера, обложки и тексты песен."
seo_title: "Загрузка треков Яндекс Музыки на Python: lossless, MP3, поток"
---

# Загрузка треков

| Задача | Чем пользоваться |
|--------|------------------|
| Сохранить MP3 или AAC в файл | [`track.download()`](#mp3-и-aac) |
| Получить lossless | [`track.get_file_info()`](#lossless-и-выбор-качества) |
| Слушать, не дожидаясь всего файла | [`download_info.stream()`](#потоковая-загрузка) |
| Отдать ссылку плееру | [`download_info.url`](#ссылка-для-плеера) |

Полные треки доступны с [токеном](token.md), для lossless нужна подписка. Без авторизации API отдаёт первые 30 секунд.

## MP3 и AAC

```python
track = client.tracks('33311009')[0]

track.download('track.mp3')                                 # mp3, 192 kbps
track.download('track.mp3', codec='mp3', bitrate_in_kbps=320)
data = track.download_bytes()                               # в память
```

Доступные варианты возвращает `get_download_info()`:

```python
for info in track.get_download_info():
    print(info.codec, info.bitrate_in_kbps)
```

Если такого сочетания кодека и битрейта нет, выбрасывается {class}`~yandex_music.exceptions.InvalidBitrateError`.

## Lossless и выбор качества

```python
info = track.get_file_info(quality='lossless')
file = info.download_info

print(file.quality, file.codec, file.bitrate)
file.download('track.m4a' if file.codec.endswith('-mp4') else f'track.{file.codec}')
```

| `quality` | Качество |
|-----------|----------|
| `lossless` | Без потерь |
| `hq` | Высокое |
| `nq` | Обычное |

Если трека нет в запрошенном качестве, сервер вернёт лучшее из доступных. Поэтому проверяйте `file.quality` и `file.codec`. Допустимые кодеки можно ограничить параметром `codecs`. Окончание `-mp4` в названии кодека означает контейнер MP4.

Со способом доставки `transport='encraw'` файл приходит зашифрованным, библиотека расшифровывает его сама. Для этого установите `pip install 'yandex-music[crypto]'`.

## Потоковая загрузка

`stream()` отдаёт файл частями. После обрыва связи загрузка продолжается с того же байта, устаревшая ссылка обновляется сама.

::::{tab-set}

:::{tab-item} Синхронно
:sync: sync

```python
info = client.tracks_file_info('33311009', quality='hq')

for chunk in info.download_info.stream():
    ...  # передайте данные плееру
```
:::

:::{tab-item} Асинхронно
:sync: async

```python
info = await client.tracks_file_info('33311009', quality='hq')

async for chunk in info.download_info.stream_async():
    ...  # передайте данные плееру
```
:::

::::

`stream(start=...)` начинает с нужного байта, размер файла возвращает `get_size()`.

## Ссылка для плеера

Если проигрыватель открывает ссылки сам, передайте ему адрес файла:

```python
info = client.tracks_file_info('33311009', quality='hq', transport='raw')
print(info.download_info.url)
```

Ссылка временная: получайте её перед воспроизведением и не сохраняйте.

## Обложка

```python
track.download_cover('cover.jpg', size='1000x1000')
print(track.get_cover_url('400x400'))
```

## Текст песни

```python
lyrics = client.tracks_lyrics('33311009', format_='LRC')
print(lyrics.fetch_lyrics())
```

`LRC` возвращает текст с временными метками, `TEXT` без них. Если текста у трека нет, выбрасывается {class}`~yandex_music.exceptions.NotFoundError`.

## Справочник

- {class}`~yandex_music.track.track.Track`: трек и его сокращения.
- {class}`~yandex_music.track.file_download_info.FileDownloadInfo`: `download`, `stream`, `get_size`.
- {meth}`tracks_file_info <yandex_music._client.tracks.TracksMixin.tracks_file_info>` и {meth}`tracks_file_info_batch <yandex_music._client.tracks.TracksMixin.tracks_file_info_batch>`: файлы одного и нескольких треков.
