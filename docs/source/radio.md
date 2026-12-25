---
description: "«Моя волна» и радио Яндекс Музыки на Python: сессии с обратной связью, настройки волны, свой плеер с бесконечной очередью, коллекция волн, комнаты, генеративная музыка."
seo_title: "«Моя волна» и радио Яндекс Музыки на Python"
---

# 📻 Радио

Радио (внутреннее название rotor) представляет собой бесконечный поток треков, который подбирается под пользователя и уточняется по ходу прослушивания. Сюда относятся «Моя волна», волны по занятиям и настроению, потоки по жанру, исполнителю, альбому или треку, а также генеративные станции с музыкой от нейросети.

| Задача | Чем пользоваться |
|--------|------------------|
| Слушать волну на своём устройстве и управлять ею с телефона | [`YnisonPlayer` и `QueueBuilder`](#волна-в-своём-плеере) |
| Получать треки и самому решать, что с ними делать | [Сессии радио](#сессии-радио) |
| Запустить волну на телефоне или колонке | [Пульт Ynison](#волна-на-другом-устройстве) |
| Сохранить волну или слушать её вместе | [Коллекция](#коллекция-волн) и [комнаты](#комнаты) |
| Включить музыку от нейросети | [Генеративные станции](#генеративные-станции) |

Для радио нужен [токен](token.md).

## Сиды и волны

Любая волна описывается набором **сидов**, строк вида `тип:тег`:

| Сид | Что играет |
|-----|------------|
| `user:onyourwave` | Моя волна |
| `activity:wake-up`, `mood:sad` | Волна по занятию или настроению |
| `genre:rock` | Поток по жанру |
| `artist:12345`, `album:12345`, `track:12345` | Поток по исполнителю, альбому или треку |
| `settingDiversity:discover`, `settingLanguage:russian` | Настройки волны: характер, язык, настроение |

Сиды можно комбинировать: `['user:onyourwave', 'settingDiversity:discover']` даёт «Моя волна» только с незнакомыми треками.

Доступные занятия и значения настроек возвращает {meth}`rotor_wave_settings <yandex_music._client.wave.WaveMixin.rotor_wave_settings>`. У каждого значения настройки есть готовый сид в поле {attr}`serialized_seed <yandex_music.rotor.value.Value.serialized_seed>`:

``` python
settings = client.rotor_wave_settings()

for block in settings.blocks:
    for station in block.items:
        print(station.name, f'{station.id.type}:{station.id.tag}')  # Просыпаюсь activity:wake-up

for value in settings.setting_restrictions.diversity.possible_values:
    print(value.name, value.serialized_seed)  # Незнакомое settingDiversity:discover
```

Параметр `seeds` у того же метода возвращает настройки, доступные для выбранной волны.

## Волна в своём плеере

Самый короткий путь к бесконечной музыке: [плеер Ynison](ynison.md#свой-плеер). Программа появится в списке устройств Яндекс Музыки, а библиотека сама создаст сессию, запросит следующие треки и продолжит волну. Вам остаётся воспроизвести звук.

```bash
pip install -U 'yandex-music[ynison]'
```

``` python
from yandex_music import Client
from yandex_music.ynison import PlayReporter, QueueBuilder, YnisonPlayer
from yandex_music.ynison.playback import DeviceProfile, PlayerHandler, Source


class MyHandler(PlayerHandler):
    def load(self, item, position_ms, paused):
        info = music.tracks_file_info(item.id, quality='hq', transport='raw')
        print(item.title, info.download_info.url)  # откройте ссылку в своём проигрывателе

    def play(self): ...
    def pause(self): ...
    def seek(self, position_ms): ...
    def stop(self): ...
    def set_volume(self, volume): ...
    def set_speed(self, speed): ...


music = Client(token).init()
player = YnisonPlayer(token, MyHandler(), DeviceProfile(title='Кухня'), queue_provider=QueueBuilder(music))

with PlayReporter(music, player), player.session():
    player.activate()
    input('Enter: включить волну на этом устройстве')
    player.start(Source.wave(['user:onyourwave', 'settingDiversity:discover']))
    input('Enter: выход')
```

- {class}`~yandex_music.ynison.queue_builder.QueueBuilder` собирает очередь по сидам и догружает её, пока волна играет.
- {class}`~yandex_music.ynison.play_reporter.PlayReporter` отправляет обратную связь: рекомендации учитывают, что дослушали, а что пропустили. Без него волна играет, но не подстраивается. Отчёты меняют историю и рекомендации аккаунта.
- Когда трек доиграл, вызовите `player.report_finished(item)`: плеер перейдёт к следующему. Раз в секунду сообщайте позицию через `report_progress()`.

Работающая программа со звуком: [плеер Ynison на mpv](examples.ynison_player.md). Все методы плеера описаны в разделе [«Свой плеер»](ynison.md#свой-плеер), сборка очередей в разделе [«Сборка очередей и волна»](ynison.md#сборка-очередей-и-волна).

### Волна на другом устройстве

Пульт запускает волну там, где сейчас играет музыка, например на телефоне:

``` python
from yandex_music import Client
from yandex_music.ynison import QueueBuilder, YnisonClient
from yandex_music.ynison.playback import Source

music = Client(token).init()

with YnisonClient(token, queue_provider=QueueBuilder(music)).session() as remote:
    remote.start(Source.wave(['activity:wake-up']))
```

## Сессии радио

Если Ynison не нужен, работайте с сессиями напрямую: ими пользуются приложения Яндекс Музыки. Сессия создаётся по сидам, выдаёт треки партиями и принимает обратную связь о прослушивании, по которой подбирает следующие треки.

``` python
session = client.rotor_session_new(['user:onyourwave'])
client.rotor_session_feedback_radio_started(session.radio_session_id, session.batch_id)

played = []
for item in session.sequence:
    track = item.track
    played.append(track.track_id)

    client.rotor_session_feedback_track_started(session.radio_session_id, track.id, session.batch_id)
    # ... воспроизведение трека ...
    client.rotor_session_feedback_track_finished(
        session.radio_session_id, track.id, track.duration_ms / 1000, session.batch_id
    )

# Следующая партия: передайте уже сыгранные треки, чтобы они не повторились
more = client.rotor_session_tracks(session.radio_session_id, queue=played)
```

Полный интерактивный пример с воспроизведением: [консольное радио «Моя волна»](examples.wave_radio.md).

### Обратная связь

Для частых событий есть отдельные методы: `rotor_session_feedback_radio_started`, `..._track_started`, `..._track_finished` и `..._skip`. Остальные события отправляются через {meth}`rotor_session_feedback <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_feedback>` с моделью {class}`yandex_music.SessionEvent`:

``` python
from yandex_music import SessionEvent, SessionPlayable

event = SessionEvent('like', '2024-01-01T12:00:00.000Z', track_id='12345')
client.rotor_session_feedback(session.radio_session_id, event, session.batch_id)

# События playableItem* описывают проигрываемый объект: трек или клип
event = SessionEvent('playableItemStarted', '2024-01-01T12:00:00.000Z', playable=SessionPlayable('clip', id='12345'))
client.rotor_session_feedback(session.radio_session_id, event)
```

Обязательные поля зависят от типа события:

| События | Обязательные поля, кроме `timestamp` |
|---------|--------------------------------------|
| `radioStarted`, `combinedQueueStarted`, `ad` | нет |
| `trackStarted`, `like`, `unlike`, `undislike` | `track_id` |
| `trackFinished`, `skip`, `dislike` | `track_id`, `total_played_seconds` |
| `playableItemStarted`, `playableItemLike`, `playableItemUnlike`, `playableItemUndislike` | `playable` |
| `playableItemFinished`, `playableItemSkip`, `playableItemDislike` | `playable`, `total_played_seconds` |

:::{note}
События `like` и `dislike` влияют только на рекомендации в текущей сессии и **не меняют** коллекцию пользователя. Чтобы трек попал в «Мне нравится», используйте {meth}`users_likes_tracks_add <yandex_music._client.likes.LikesMixin.users_likes_tracks_add>`.

Время события передавайте строкой в формате ISO 8601 (`2024-01-01T12:00:00.000Z`). Методы-сокращения подставляют текущее время сами.
:::

Несколько событий можно отправить одним запросом: {meth}`rotor_session_feedbacks <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_feedbacks>` для одной сессии и {meth}`rotor_sessions_feedbacks <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_sessions_feedbacks>` сразу для нескольких. Обратную связь можно передать и вместе с запросом следующей партии: параметр `feedbacks` у {meth}`rotor_session_tracks <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_tracks>`.

### Параметры и состояние сессии

{meth}`rotor_session_new <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_new>` принимает и дополнительные условия:

| Параметр | Что делает |
|----------|------------|
| `queue` | Уже сыгранные треки, чтобы они не повторились |
| `track_to_start_from` | Трек, с которого начинается волна |
| `incognito` | Прослушивания не влияют на рекомендации |
| `child` | Детский режим |
| `allow_explicit` | Разрешить треки с ненормативной лексикой |

Сессия живёт на сервере ограниченное время. Если он её уже не помнит, поле {attr}`unknown_session <yandex_music.rotor.rotor_session_tracks.RotorSessionTracks.unknown_session>` в ответе равно `True`: создайте новую и передайте сыгранные треки в `queue`. {meth}`rotor_session_info <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_info>` возвращает сиды, время создания и последнего обращения:

``` python
info = client.rotor_session_info(session.radio_session_id)
print(info.accepted_seeds, info.terminated, info.last_access)
```

{meth}`rotor_session_clone <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_session_clone>` создаёт новую сессию с теми же сидами.

### Волна без сети

Приложение с офлайн-режимом может спросить, какие треки держать в кеше. {meth}`rotor_cache_recommendation <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_cache_recommendation>` по списку сохранённых треков и свободному месту возвращает, что добавить и что удалить.

### Последняя волна

{meth}`rotor_wave_last <yandex_music._client.wave.WaveMixin.rotor_wave_last>` возвращает волну, которую пользователь запускал последней (она обновляется при создании сессии), а {meth}`rotor_wave_last_reset <yandex_music._client.wave.WaveMixin.rotor_wave_last_reset>` сбрасывает её на «Мою волну».

## Коллекция волн

{meth}`collection_waves <yandex_music._client.wave.WaveMixin.collection_waves>` возвращает сохранённые волны и комнаты. Волны задаются списками сидов:

``` python
client.collection_waves_like([['genre:rock']])

waves = client.collection_waves(filter_='liked')
for item in waves.content:
    if item.data.wave is not None:
        print(item.data.wave.name, item.data.wave.seeds)

client.collection_waves_unlike([['genre:rock']])
```

Известные значения `filter_`: `all`, `liked`, `rooms`. Следующую страницу открывает `page_token` из `waves.next_page_token`. Информацию сразу о нескольких волнах возвращает {meth}`waves_batch <yandex_music._client.wave.WaveMixin.waves_batch>`.

### Комнаты

В комнате одну волну слушают несколько человек, рекомендации подбираются для всех участников.

``` python
room = client.wave_room_create()
client.wave_room_rename(room.id, 'Поездка')

for room in client.wave_rooms():
    print(room.name, len(room.members))
```

Войти в комнату и выйти из неё позволяют {meth}`wave_room_enter <yandex_music._client.wave_rooms.WaveRoomsMixin.wave_room_enter>` и {meth}`wave_room_exit <yandex_music._client.wave_rooms.WaveRoomsMixin.wave_room_exit>`. Число комнат ограничено: при превышении API возвращает ошибку `ROOM_LIMIT_EXCEEDED`.

## Комбинированные сессии

Комбинированная сессия смешивает треки и клипы (например, подборка «Время клипов»). Витрину возвращает {meth}`rotor_combined_session_landing <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_combined_session_landing>`, сессию создаёт {meth}`rotor_combined_session_new <yandex_music._client.rotor_sessions.RotorSessionsMixin.rotor_combined_session_new>`:

``` python
landing = client.rotor_combined_session_landing(['CLIP', 'TRACK'])
for item in landing.list:
    print(item.type, item.data.title)  # CLIP Pieces
```

## Генеративные станции

Генеративные станции (`generative:focus`, `generative:energy`, `generative:calm`, `generative:relax`) играют бесконечный поток музыки, созданной нейросетью. Вместо треков у них один аудиопоток:

``` python
stream = client.rotor_station_stream('generative:focus')
print(stream.data.title, stream.stream.url)  # Вдохновение https://...

state = client.rotor_station_stream_feedback('generative:focus', 'streamPlay', stream.stream.id)
print(state.not_paused)  # True
```

Известные типы обратной связи генеративных станций: `streamStarted`, `streamPlay`, `streamPause`.

## FM-радио: регионы

{meth}`radio_regions <yandex_music._client.radio_regions.RadioRegionsMixin.radio_regions>` возвращает регионы, для которых доступны FM-станции, а {meth}`radio_user_region <yandex_music._client.radio_regions.RadioRegionsMixin.radio_user_region>` регион пользователя:

``` python
for region in client.radio_regions().regions:
    print(region.slug, region.name)
```

## Станции (устаревший интерфейс)

До появления сессий радио работало через станции: {meth}`rotor_station_tracks <yandex_music._client.radio.RadioMixin.rotor_station_tracks>` выдаёт партию треков, а {meth}`rotor_station_feedback <yandex_music._client.radio.RadioMixin.rotor_station_feedback>` принимает обратную связь. Этот интерфейс по-прежнему работает, но для нового кода лучше использовать сессии: ответ станции уже содержит идентификатор сессии ({attr}`radio_session_id <yandex_music.rotor.station_tracks_result.StationTracksResult.radio_session_id>`), а новые возможности (события `playableItem*`, комбинированные сессии) доступны только в сессиях.

Интерфейс станций остаётся полезным для получения информации о станциях: {meth}`rotor_stations_list <yandex_music._client.radio.RadioMixin.rotor_stations_list>`, {meth}`rotor_stations_dashboard <yandex_music._client.radio.RadioMixin.rotor_stations_dashboard>`, {meth}`rotor_station_info <yandex_music._client.radio.RadioMixin.rotor_station_info>` и сохранённых настроек волны {meth}`rotor_station_settings2 <yandex_music._client.radio.RadioMixin.rotor_station_settings2>`.

## Справочник

```{eval-rst}
.. grid:: 2
   :gutter: 2

   .. grid-item-card:: :octicon:`broadcast;1em;sd-mr-1` Сессии радио
      :link: yandex_music._client.rotor_sessions
      :link-type: doc

      ``rotor_session_new``, ``rotor_session_tracks``, ``rotor_session_clone``, ``rotor_session_feedback``, ``rotor_session_feedbacks``, ``rotor_sessions_feedbacks``, ``rotor_session_info``, ``rotor_cache_recommendation``, ``rotor_combined_session_new``, ``rotor_combined_session_next``, ``rotor_combined_session_landing``

   .. grid-item-card:: :octicon:`pulse;1em;sd-mr-1` Волна
      :link: yandex_music._client.wave
      :link-type: doc

      ``rotor_wave_settings``, ``rotor_wave_last``, ``rotor_wave_last_reset``, ``collection_waves``, ``collection_waves_like``, ``collection_waves_unlike``, ``waves_batch``, ``wave_share_create``, ``wave_share``

   .. grid-item-card:: :octicon:`people;1em;sd-mr-1` Комнаты
      :link: yandex_music._client.wave_rooms
      :link-type: doc

      ``wave_rooms``, ``wave_room_create``, ``wave_room``, ``wave_room_rename``, ``wave_room_enter``, ``wave_room_exit``, ``wave_room_resolve``

   .. grid-item-card:: :octicon:`location;1em;sd-mr-1` Регионы FM-радио
      :link: yandex_music._client.radio_regions
      :link-type: doc

      ``radio_regions``, ``radio_region``, ``radio_user_region``

   .. grid-item-card:: :octicon:`rss;1em;sd-mr-1` Станции
      :link: yandex_music._client.radio
      :link-type: doc

      ``rotor_stations_list``, ``rotor_stations_dashboard``, ``rotor_station_info``, ``rotor_station_tracks``, ``rotor_station_feedback``, ``rotor_station_settings2``, ``rotor_station_stream``, ``rotor_station_stream_feedback``, ``rotor_account_status``

   .. grid-item-card:: :octicon:`file-binary;1em;sd-mr-1` Модели
      :link: yandex_music.rotor
      :link-type: doc

      ``RotorSession``, ``RotorSessionTracks``, ``SessionEvent``, ``SessionFeedback``, ``CombinedSession``, ``GenerativeStream``, ``Station``, ``Sequence`` и другие
```
