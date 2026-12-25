---
description: "Как скачать трек из Яндекс Музыки на Python: lossless FLAC, AAC и MP3, потоковая загрузка с любого места, прямые ссылки для плеера, обложки и тексты песен."
seo_title: "Загрузка треков Яндекс Музыки на Python: lossless, MP3, поток"
---

# Загрузка треков

| Задача | Чем пользоваться |
|--------|------------------|
| Сохранить трек в файл | [`track.get_file_info()`](#mp3) и `download()` |
| Получить lossless | [`get_file_info(quality='lossless')`](#lossless-и-выбор-качества) |
| Слушать, не дожидаясь всего файла | [`download_info.stream()`](#потоковая-загрузка) |
| Отдать ссылку плееру | [`download_info.url`](#ссылка-для-плеера) |

Нужен [токен](token.md), для lossless ещё и подписка. Что доступно без него, рассказано в разделе [«Короткая запись и загрузка без токена»](#короткая-запись-и-загрузка-без-токена).

## MP3

```python
track = client.tracks('33311009')[0]

info = track.get_file_info(quality='hq', codecs=['mp3'])
info.download_info.download('track.mp3')
data = info.download_info.download_bytes()  # в память
```

`hq` запрашивает лучший MP3, обычно 320 kbps, `nq` обычный, 192 kbps. Если 320 kbps у трека нет, придёт 192. Что получилось, показывает `info.download_info.bitrate`.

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

Если трека нет в запрошенном качестве, сервер вернёт лучшее из доступных. Поэтому смотрите на `file.codec`: для lossless это `flac` или `flac-mp4`. Поле `file.quality` может быть равно `lossless` и у файла AAC. Допустимые кодеки можно ограничить параметром `codecs`. Окончание `-mp4` в названии кодека означает контейнер MP4.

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

## Короткая запись и загрузка без токена

`track.download()` и `track.download_bytes()` загружают трек одним вызовом. По умолчанию это MP3, 192 kbps:

```python
track.download('track.mp3')
track.download('track.mp3', bitrate_in_kbps=320)
```

Если у трека нет такого сочетания кодека и битрейта, выбрасывается {class}`~yandex_music.exceptions.InvalidBitrateError`.

Без токена `get_file_info()` недоступен, а `track.download()` получает отрывок в 30 секунд. Из некоторых стран загрузка без токена может быть закрыта, тогда API отвечает ошибкой 451.

:::{warning}
`track.get_download_info()` работает через старый метод API `download-info`. Через него же `track.download()` загружает AAC и треки без токена. Некоторым аккаунтам этот метод отдаёт вместо трека короткую заглушку, ошибки при этом нет. С токеном выбирайте MP3 или `get_file_info()`.
:::

## Реклама для аккаунтов без подписки

Если вы пишете свой плеер, уважайте бесплатный тариф: между треками там может играть реклама. {meth}`ads_after_track <yandex_music._client.ads.AdsMixin.ads_after_track>` сообщает, нужна ли она и с какими параметрами её запросить:

```python
result = client.ads_after_track(next_track_id='10994777', prev_track_id='33311009')

if result and result.ad and result.ad.is_required(played_share=1.0):
    params = result.ad.ads_params
    print('Нужна реклама:', params.partner_id, params.category_id)
```

В `played_share` передайте прослушанную долю трека: для дослушанных и пропущенных треков решение может отличаться. С подпиской метод возвращает `None`.

Сам ролик загружает рекламный модуль Яндекса, в библиотеке его нет. Когда реклама проиграна, сообщите об этом через `client.ads_save(track_id='33311009')`.

## Справочник

- {class}`~yandex_music.track.track.Track`: трек и его сокращения.
- {class}`~yandex_music.track.file_download_info.FileDownloadInfo`: `download`, `stream`, `get_size`.
- {meth}`tracks_file_info <yandex_music._client.tracks.TracksMixin.tracks_file_info>` и {meth}`tracks_file_info_batch <yandex_music._client.tracks.TracksMixin.tracks_file_info_batch>`: файлы одного и нескольких треков.
- {class}`~yandex_music.ads.ad.Ad`: решение о рекламе после трека.
