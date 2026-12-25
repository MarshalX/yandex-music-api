---
description: "Готовые решения для API Яндекс Музыки на Python: поиск, скачивание плейлиста, лайки, правка плейлистов, тексты песен, чарт, история, загрузка своих треков, текущий трек."
seo_title: "Рецепты: API Яндекс Музыки на Python"
---

# Рецепты

Короткие решения частых задач. Во всех примерах уже есть клиент с [токеном](token.md):

```python
from yandex_music import Client

client = Client('token').init()
```

С `ClientAsync` добавьте `await`, а у методов самих объектов ещё и суффикс `_async`: `await track.get_file_info_async()`.

## Каталог

### Найти трек

```python
result = client.search('Imagine Dragons Believer', type_='track')

for track in result.tracks.results[:5]:
    print(track.track_id, ', '.join(track.artists_name()), '-', track.title)
```

`type_` принимает `all`, `artist`, `user`, `album`, `playlist`, `track`, `podcast` и `podcast_episode`. С `all` в поле `best` приходит лучшее совпадение, его вид указан в `result.best.type`.

### Получить трек по ссылке

```python
from urllib.parse import urlparse

url = 'https://music.yandex.ru/album/5568718/track/33311009'
track_id = urlparse(url).path.split('/')[-1]
track = client.tracks(track_id)[0]
```

### Все треки альбома

```python
album = client.albums_with_tracks(5568718)

for number, disc in enumerate(album.volumes, 1):
    for track in disc:
        print(number, track.title)
```

### Все треки исполнителя

```python
page = 0
while True:
    result = client.artists_tracks(3121, page=page, page_size=100)
    if not result.tracks:
        break
    for track in result.tracks:
        print(track.title)
    page += 1
```

### Чарт

```python
for item in client.chart('russia').chart.tracks[:10]:
    print(item.chart.position, item.track.title)
```

## Коллекция

### Скачать «Мне нравится»

```python
from pathlib import Path

folder = Path('likes')
folder.mkdir(exist_ok=True)

for track in client.users_likes_tracks().fetch_tracks():
    if not track.available:
        continue
    path = folder / f'{track.id}.mp3'
    if not path.exists():
        info = track.get_file_info(quality='hq', codecs=['mp3'])
        info.download_info.download(str(path))
```

Номер в имени файла защищает от символов, которые не допускает файловая система. Lossless и потоковая загрузка описаны на странице [Загрузка треков](tracks.md).

### Поставить и убрать лайк

```python
client.users_likes_tracks_add('10994777')
client.users_likes_tracks_remove('10994777')
```

Для альбомов, исполнителей и плейлистов есть такие же методы: `users_likes_albums_add`, `users_likes_artists_add`, `users_likes_playlists_add`.

### История прослушиваний

```python
history = client.music_history(full_models_count=20)

for day in history.history_tabs:
    print(day.date)
    for group in day.items:
        for item in group.tracks:
            if item.data.full_model is not None:
                print('  ', item.data.full_model.title)
```

## Плейлисты

### Создать плейлист и добавить треки

```python
from yandex_music.utils.difference import Difference

playlist = client.users_playlists_create('В дорогу', visibility='private')

diff = Difference().add_insert(0, ['33311009:5568718', '10994777:1193829'])
playlist = client.users_playlists_change(playlist.kind, diff.to_json(), revision=playlist.revision)
```

Трек задаётся номером вместе с альбомом. `revision` растёт с каждой правкой. Берите его из последнего ответа, иначе сервер отклонит изменение.

### Удалить трек

```python
playlist = client.users_playlists(playlist.kind)
playlist = playlist.delete_tracks(0, 1)  # первый трек
```

### Поставить свою обложку

```python
client.users_playlists_cover_upload(playlist.kind, 'cover.jpg')
```

### Загрузить свой трек

```python
upload = client.ugc_upload_url('demo.mp3', playlist.kind)
client.ugc_upload_file(upload, 'demo.mp3')
```

Трек появится в плейлисте, когда сервер обработает файл.

## Текст песни

```python
from yandex_music.exceptions import NotFoundError

try:
    print(client.tracks_lyrics('33311009', format_='LRC').fetch_lyrics())
except NotFoundError:
    print('Текста нет')
```

## Воспроизведение

### Что играет сейчас

```bash
pip install -U 'yandex-music[ynison]'
```

```python
from yandex_music.ynison import simple

track = simple.get_current_track('token')
print(track.title if track else 'Ничего не играет')
```

Постоянная подписка, пауза, громкость и другие устройства описаны на странице [Ynison](ynison.md).

### Включить «Мою волну»

```python
session = client.rotor_session_new(['user:onyourwave'])

for item in session.sequence:
    print(', '.join(item.track.artists_name()), '-', item.track.title)
```

Следующие партии, обратная связь и волна в своём плеере описаны на странице [Радио](radio.md).

## Нет нужного рецепта

Поищите метод в [справочнике HTTP API](https://ym.marshal.dev/api/): у каждого из 299 методов там есть пример вызова через библиотеку. Более крупные программы собраны в [примерах](examples.md).
