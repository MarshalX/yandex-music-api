---
description: "Ynison на Python: узнать, что играет в Яндекс Музыке, управлять воспроизведением на телефоне и колонке, сделать свой плеер в списке устройств."
seo_title: "Ynison: текущий трек, пульт и свой плеер Яндекс Музыки на Python"
---

# 📡 Ynison

Ynison это внутренний элемент Яндекс Музыки, по которому приложения синхронизируют состояние плеера между устройствами и управляют воспроизведением удалённо (пауза/продолжить, переключение трека, громкость, список подключённых устройств).

## Установка

Модуль требует дополнительных зависимостей и по умолчанию не устанавливается:

``` bash
pip install 'yandex-music[ynison]'
```

Без этих зависимостей основная библиотека продолжит работать, только попытка импортировать `yandex_music.ynison` приведёт к явному `ImportError` с инструкцией по установке.

## Простые интерфейсы

Разовые функции для типичных сценариев «открыть соединение, выполнить одно действие, закрыть». Блокирующие в `simple` и корутины в `simple_async`.

``` python
from yandex_music.ynison import simple

track = simple.get_current_track(token)
simple.pause(token)
simple.next_track(token)
```

``` python
import asyncio
from yandex_music.ynison import simple_async


async def main():
    track = await simple_async.get_current_track(token)
    await simple_async.pause(token)


asyncio.run(main())
```

Каждый вызов открывает новое соединение, поэтому для серии команд или подписки на изменения удобнее [постоянное соединение](#постоянное-соединение).

```{eval-rst}
.. grid:: 2
   :gutter: 2

   .. grid-item-card:: :octicon:`sync;1em;sd-mr-1` Синхронный интерфейс
      :link: yandex_music.ynison.simple
      :link-type: doc

      ``get_state``, ``get_current_track``, ``get_devices``, ``get_active_device``, ``pause``, ``resume``, ``next_track``, ``previous_track``, ``set_volume``

   .. grid-item-card:: :octicon:`zap;1em;sd-mr-1` Асинхронный интерфейс
      :link: yandex_music.ynison.simple_async
      :link-type: doc

      ``get_state``, ``get_current_track``, ``get_devices``, ``get_active_device``, ``pause``, ``resume``, ``next_track``, ``previous_track``, ``set_volume``
```

## Постоянное соединение

{class}`YnisonClient <yandex_music.ynison.client.YnisonClient>` (блокирующий) и {class}`YnisonClientAsync <yandex_music.ynison.client_async.YnisonClientAsync>` (корутины) держат одно соединение и предоставляют одинаковый интерфейс. Проще всего работать через контекстный менеджер `session()`: он подключается, дожидается первого состояния от сервера и отключается при выходе из блока.

``` python
from yandex_music.ynison import YnisonClient

with YnisonClient(token).session() as client:
    print(client.current_playable.title)
    print(client.active_device.info.title)

    client.pause()
    client.next_track()
    client.set_volume(0.5)
```

``` python
import asyncio
from yandex_music.ynison import YnisonClientAsync


async def main():
    async with YnisonClientAsync(token).session() as client:
        print(client.current_playable.title)
        await client.resume()


asyncio.run(main())
```

Команды управления:

- `play()`, `pause()`, `resume()`: продолжение и пауза на активном устройстве. Текущая позиция трека сохраняется.
- `next_track()`, `previous_track(force=True)`: переключение трека с учётом перемешивания. С `force=False` трек, который играет дольше 3,5 секунды, перематывается в начало.
- `seek(position_ms)`, `set_speed(speed)`: перемотка и скорость. Скорость это конечное число больше нуля, иначе {obj}`ValueError`.
- `play_index(index)`: запуск трека очереди по индексу.
- `set_repeat(repeat_mode)`, `set_shuffle(enabled)`: повтор и перемешивание.
- `add_tracks(tracks, at=None)`, `remove_items(indices)`, `move_item(from_index, to_index)`: правки очереди.
- `play_queue(queue)`: замена очереди.
- `start(source)`: запуск альбома, плейлиста, волны и других источников. Треки находит `queue_provider`, переданный в конструктор.
- `transfer_to(device_id)`: передача воспроизведения другому устройству.
- `set_volume(volume, target_device_id=None)`: громкость от `0.0` до `1.0` на активном или указанном устройстве.
- `send(request)`: отправка произвольного `PutYnisonStateRequest`, собранного билдерами из {mod}`yandex_music.ynison.messages`.

Во время обрыва связи `pause`, `resume`, `next_track`, `previous_track` и `set_volume` по первой версии протокола сразу завершаются ошибкой. Остальные команды, а при перебалансировке сервера и эти, ждут переподключения до 5 секунд. Индексы относятся к исходному порядку очереди, а не к порядку воспроизведения. Чтобы не попасть в чужую правку, передайте очередь, в которой выбран индекс:

``` python
queue = client.playback_state.queue
client.play_index(3, expected=queue)
```

Если очередь за это время изменилась, команда не выполнится и будет выброшено {class}`~yandex_music.exceptions.YnisonConflictError`.

Свойства:

- `state`: последнее состояние; если оно ещё не получено, выбрасывает исключение.
- `latest_state`: последнее состояние или `None`.
- `current_playable`, `active_device`: текущий трек и активное устройство или `None`.
- `device_id`: идентификатор этого клиента в Ynison-сессии.
- `is_running`: запущен ли цикл подключения.
- `playback_state`: состояние воспроизведения в виде {class}`~yandex_music.ynison.playback.PlaybackState`, которое не зависит от версии протокола.
- `connection_state`: отключён, подключается, пассивен или активен.
- `capabilities`: действия, которые поддерживает протокол.

Конструктор принимает `token`, `device_id=None`, `device_title='Python SDK'` (название, которое увидят другие устройства), `max_reconnect_attempts=None`, `json_backend=None`, `queue_provider=None` и [`protocol='v1'`](#версия-протокола).

### Подписка на изменения

`on_state(listener)` вызывает listener на каждое новое состояние, `on_error(listener)` вызывает его на нетерминальные ошибки: отклонённый сервером запрос, фрейм, который не удалось разобрать, и потерю соединения перед переподключением. Оба метода можно использовать как декораторы, `remove_listener(listener)` снимает подписку. Исключения в listener'ах пишутся в логгер `yandex_music.ynison` и не прерывают приём состояний.

Отдельные события приходят уже разобранными и без повторов: `on_playback` (трек, пауза, перемотка, скорость), `on_queue`, `on_devices`, `on_active_device` и `on_connection`. Обычный ход времени событий не вызывает, текущую позицию возвращает `client.playback_state.status.get_position_ms()`.

Для длительной работы вызовите `connect()`: он блокирует поток (или ожидает, в асинхронном клиенте) до вызова `disconnect()`. После отключения клиента можно подключить снова.

``` python
import threading
from yandex_music.ynison import YnisonClient

client = YnisonClient(token)


@client.on_state
def log(state):
    track = client.current_playable
    print('сейчас играет:', track.title if track else '-')


@client.on_error
def log_error(error):
    print('ошибка Ynison:', error)


threading.Thread(target=client.connect, daemon=True).start()
# ... client.pause(), client.next_track() и т.д. ...
client.disconnect()
```

В асинхронном клиенте listener'ы могут быть корутинами. Они вызываются по очереди внутри цикла приёма, поэтому долгие операции лучше выносить в отдельные задачи. Асинхронного клиента можно создать вне запущенного event loop.

### Переподключение

При обрыве соединения клиент переподключается сам, каждый раз заново получая адрес сервера. Паузы между попытками берутся из рекомендаций сервера, а keepalive-пинги настраиваются по параметрам, которые присылает сервер. `max_reconnect_attempts` ограничивает число неудачных попыток подряд; после превышения `connect()` выбрасывает последнюю ошибку. Счётчик сбрасывает первое состояние от сервера, даже если соединение сразу оборвалось. Частоту таких подключений сдерживает пауза: она растёт, пока соединение не проработает 30 секунд.

Команды пульта, на которые сервер не успел ответить до обрыва, клиент не повторяет: часть из них могла выполниться. Их количество указано в первой ошибке после обрыва, которую получает `on_error`: «Сервер закрыл соединение, команд без ответа: 3». Если соединение завершила ошибка самого сервера, например при перебалансировке, текст приходит от сервера и количества в нём нет. После переподключения сверьтесь с `playback_state` и при необходимости отправьте команду снова. По второй версии протокола сервер отвечает не на все команды, поэтому отправленные больше 5 секунд назад считаются доставленными. Активный плеер команд не теряет: он отправляет своё состояние заново.

Токен можно заменить без пересоздания клиента: `update_token(token)` применяется при следующем подключении.

Не переподключаются после неверного или истёкшего токена ({class}`~yandex_music.exceptions.YnisonUnauthorizedError`), вытеснения другим клиентом ({class}`~yandex_music.exceptions.YnisonDeviceDisplacedError`) и ошибок, после которых сервер просит не возвращаться какое-то время. Такие ошибки выбрасываются из `connect()` и `session()`.

## Свой плеер

{class}`YnisonPlayer <yandex_music.ynison.player.YnisonPlayer>` и {class}`YnisonPlayerAsync <yandex_music.ynison.player_async.YnisonPlayerAsync>` превращают программу в устройство, на котором можно слушать музыку из приложений Яндекса. Звук играет ваш код: реализуйте {class}`~yandex_music.ynison.playback.PlayerHandler`. Очередь, переходы между треками, эхо своих изменений и переподключения берёт на себя библиотека.

``` python
from yandex_music.ynison import YnisonPlayer
from yandex_music.ynison.playback import DeviceProfile, PlayerHandler


class MyHandler(PlayerHandler):
    def load(self, item, position_ms, paused): ...
    def play(self): ...
    def pause(self): ...
    def seek(self, position_ms): ...
    def stop(self): ...
    def set_volume(self, volume): ...
    def set_speed(self, speed): ...


player = YnisonPlayer(
    token,
    handler=MyHandler(),
    device=DeviceProfile(title='Кухня', app_name='my-app', app_version='1.0'),
)
player.connect()
```

`connect()` работает до вызова `disconnect()`. Устройство появится в списке приложения, и музыку на нём можно будет запустить с телефона. Чтобы управлять плеером из той же программы, подключайтесь через `session()`, как в примерах ниже.

В асинхронном плеере методы обработчика могут быть корутинами:

``` python
import asyncio
from yandex_music.ynison import YnisonPlayerAsync
from yandex_music.ynison.playback import DeviceProfile, PlayerHandler


class MyHandlerAsync(PlayerHandler):
    async def load(self, item, position_ms, paused): ...
    async def play(self): ...
    async def pause(self): ...
    async def seek(self, position_ms): ...
    async def stop(self): ...
    async def set_volume(self, volume): ...
    async def set_speed(self, speed): ...


async def main():
    player = YnisonPlayerAsync(token, handler=MyHandlerAsync(), device=DeviceProfile(title='Кухня'))
    await player.connect()


asyncio.run(main())
```

О том, что происходит со звуком, приложение сообщает плееру:

| Метод | Когда вызывать |
|-------|----------------|
| `report_progress(position_ms, duration_ms)` | Примерно раз в секунду. На сервер уходят только позиции, которых он не ожидает. |
| `report_paused()`, `report_playing()` | Паузу или продолжение нажали на самом устройстве. |
| `report_finished(item)` | Трек доиграл. Следующий выбирается с учётом повтора, перемешивания и волны. Передавайте трек из `load`: тогда опоздавшее сообщение не пропустит новый трек. |
| `report_volume(volume)` | Громкость изменили на самом устройстве. |
| `report_track_info(item, title, cover_url)` | Приложение само узнало название и обложку трека, у которого их не было. Нужно для [второй версии протокола](#версия-протокола). |
| `report_error(item, error)` | Трек не играет. Он пропускается, а после нескольких ошибок подряд воспроизведение останавливается. |

`activate()` забирает воспроизведение на это устройство, `release()` отдаёт. Команды пульта у плеера те же: на активном устройстве они выполняются сразу, на пассивном отправляются активному.

Оба метода только отправляют запрос. Если сервер не ответил за 5 секунд, `on_error` получает {class}`~yandex_music.exceptions.YnisonTimeoutError`. Запуск очереди ждёт активности 10 секунд, потом `on_error` получает ту же ошибку, а по второй версии протокола {class}`~yandex_music.exceptions.YnisonConflictError`. Срок проверяется при следующей команде или сообщении сервера, `report_progress()` его не проверяет. После неудачного `activate()` устройство остаётся пассивным, после `release()` остаётся активным на паузе. Повторный вызов снова отправляет запрос.

При обрыве связи звук не прерывается. После переподключения плеер отправляет текущее состояние, а если воспроизведение за это время забрало другое устройство, вызывает `stop()`.

`queue_provider` ({class}`~yandex_music.ynison.playback.QueueProvider` или {class}`~yandex_music.ynison.playback.QueueProviderAsync`) собирает очереди для `start(source)` и продолжает волну.

Готовая реализация описана в разделе [«Сборка очередей и волна»](#сборка-очередей-и-волна).

Полный пример с mpv: [плеер Ynison](examples.ynison_player.md).

### Звук трека

В `load` приходит {class}`~yandex_music.ynison.playback.QueueItem`. Сам звук загружается обычным клиентом: {meth}`tracks_file_info <yandex_music._client.tracks.TracksMixin.tracks_file_info>` возвращает ссылку на файл, а метод {meth}`stream <yandex_music.track.file_download_info.FileDownloadInfo.stream>` отдаёт его частями, не дожидаясь полной загрузки.

``` python
from yandex_music import Client

music = Client(token).init()


def read_audio(item):
    info = music.tracks_file_info(item.id, quality='hq')
    for chunk in info.download_info.stream():
        yield chunk
```

``` python
from yandex_music import ClientAsync

music = ClientAsync(token)


async def read_audio(item):
    info = await music.tracks_file_info(item.id, quality='hq')
    async for chunk in info.download_info.stream_async():
        yield chunk
```

После обрыва связи загрузка продолжается с того же места, устаревшая ссылка обновляется сама. `stream(start=...)` начинает с нужного байта, размер файла возвращает `get_size()`. Для способа доставки `encraw` нужен экстра `crypto`: `pip install 'yandex-music[crypto]'`. Если проигрыватель сам открывает ссылки, передайте ему `info.download_info.url`, полученный с `transport='raw'`.

### Сборка очередей и волна

{class}`QueueBuilder <yandex_music.ynison.queue_builder.QueueBuilder>` и {class}`QueueBuilderAsync <yandex_music.ynison.queue_builder_async.QueueBuilderAsync>` превращают альбом, плейлист, артиста, похожие треки или волну в очередь через API. Передайте сборщик плееру или пульту:

``` python
from yandex_music import Client
from yandex_music.ynison import QueueBuilder, YnisonPlayer
from yandex_music.ynison.playback import DeviceProfile, Source, StartOptions

music = Client(token).init()
player = YnisonPlayer(token, MyHandler(), DeviceProfile(title='Кухня'), queue_provider=QueueBuilder(music))

with player.session():
    player.start(Source.album('12345'), StartOptions(index=2))
    input('Enter: выход')
```

``` python
import asyncio
from yandex_music import ClientAsync
from yandex_music.ynison import QueueBuilderAsync, YnisonPlayerAsync
from yandex_music.ynison.playback import DeviceProfile, Source


async def main():
    music = await ClientAsync(token).init()
    device = DeviceProfile(title='Кухня')
    player = YnisonPlayerAsync(token, MyHandlerAsync(), device, queue_provider=QueueBuilderAsync(music))

    async with player.session():
        await player.start(Source.wave(['user:onyourwave']))
        await asyncio.Event().wait()


asyncio.run(main())
```

Другие источники:

``` python
player.start(Source.playlist('1000:3'), StartOptions(shuffle=True))
player.start(Source.artist('12345'))
player.start(Source.similar_tracks('12345'))
player.start(Source.wave(['user:onyourwave']))
```

Плейлист задаётся как `uid:kind` или UUID. Недоступные треки пропускаются. Нейромузыку, FM-радио, видеоклипы и фильтр плейлиста сборщик не поддерживает и выбрасывает {class}`~yandex_music.exceptions.YnisonUnsupportedError`.

Выпуски подкастов и главы книг идут в том порядке, в котором их вернул API: сортировка альбома (`sort_order`) не учитывается. Сохранённая позиция прослушивания тоже не учитывается, воспроизведение начинается с первого выпуска и с начала. Чтобы продолжить с нужного места, передайте `index` и `position_ms` в {class}`~yandex_music.ynison.playback.StartOptions`.

Волну можно продолжить с уже известных треков: передайте их в `items`, а рекомендации в `recommended`. `index` выбирает трек из `items` (без них допустим только `0`), `live_index` отмечает последний достигнутый. С `from_recommendation=True` воспроизведение начинается с первой рекомендации, известной или полученной от API.

Если играет другое устройство, `start` запустит музыку на нём. Чтобы забрать воспроизведение, вызовите `activate()` и дождитесь, пока `is_active` станет `True`.

Сборка очереди занимает время. Если за это время запущена другая очередь, в том числе с другого устройства и с теми же треками из другого источника, или сменилось активное устройство, результат не применяется: играет последний запуск, а прежний `start` выбрасывает {class}`~yandex_music.exceptions.YnisonConflictError`. Если запуск пришёл с другого устройства, ошибка приходит в `on_error`. Запуск, отменённый через `release()`, завершается без ошибки: в синхронном плеере после ответа `queue_provider`, в асинхронном сразу. Треки, добавленные за это время в текущую очередь, сборку не отменяют: собранная очередь заменит прежнюю вместе с ними.

Очередь из произвольных треков соберите сами и передайте в `play_queue`:

``` python
from yandex_music.ynison.playback import Queue, QueueItem

tracks = music.tracks(['12345', '67890'])
player.play_queue(Queue.from_items([QueueItem.from_track(track) for track in tracks]))
```

Когда волна подходит к концу, сначала играют рекомендации из состояния Ynison, затем следующие треки той же сессии радио. Повторы отбрасываются: если сервер прислал только уже игравшие треки, запрос повторяется, всего до трёх раз, и лишь потом они играют снова. Если за время запроса очередь заменили, ответ не применяется. Для собственного `QueueProvider` эта часть доступна отдельно: {class}`WaveQueueSource <yandex_music.ynison.wave_queue_source.WaveQueueSource>` и {class}`WaveQueueSourceAsync <yandex_music.ynison.wave_queue_source_async.WaveQueueSourceAsync>`.

Если продолжение не удалось получить из-за сети, запрос повторяется через 1, 2, 4, 8, 16 и дальше каждые 30 секунд. На каждую неудачную попытку в `on_error` приходит отдельная ошибка. Повторы идут, пока играет трек, и ещё до пяти минут после того, как треки кончились: за это время может прийти до 14 ошибок. Когда сеть вернётся, музыка продолжится сама. После паузы, которую поставил пользователь, уходит не больше одного уже назначенного запроса, и повторы прекращаются. Ответы 400 и 404 не повторяются.

### Отчёты о прослушивании

По умолчанию библиотека не сообщает Яндекс Музыке, что слушает пользователь. Для этого включите {class}`PlayReporter <yandex_music.ynison.play_reporter.PlayReporter>` или {class}`PlayReporterAsync <yandex_music.ynison.play_reporter_async.PlayReporterAsync>`:

``` python
from yandex_music.ynison import PlayReporter

with PlayReporter(music, player):
    player.connect()
```

``` python
from yandex_music.ynison import PlayReporterAsync


async def listen(music, player):
    async with PlayReporterAsync(music, player):
        await player.connect()
```

```{warning}
Отчёты меняют историю прослушиваний и рекомендации аккаунта.
```

Репортёр отправляет начало и конец каждого прослушивания, обратную связь волны, а для подкастов и книг ещё и позицию: раз в 30 секунд, на паузе и в конце. Учитываются только треки каталога и только пока звук играет это устройство.

Прослушанное время считается по позиции плеера, поэтому вызывайте `report_progress(position_ms, duration_ms)` с длительностью. Если она неизвестна, конец трека неотличим от пропуска.

### Связь, токен и вытеснение

Раздел для авторов плееров, которые работают постоянно.

**Нет связи.** Активный плеер продолжает играть и принимает команды: `pause()`, `next_track()`, `seek()`, правки очереди выполняются сразу, исключения нет. На сервер они уходят одним состоянием после переподключения. Если за это время воспроизведение забрало другое устройство, плеер вызовет `stop()`, а правки пропадут. Есть ли связь, показывает `connection_state`:

``` python
from yandex_music.ynison.playback import ConnectionState


def pause_from_button(player):
    player.pause()

    if player.connection_state is ConnectionState.ACTIVE:
        return 'пауза'

    return 'пауза, приложения увидят её после переподключения'
```

`release()` и `transfer_to()` без связи не работают: они ждут её до 5 секунд и выбрасывают {class}`~yandex_music.exceptions.YnisonConnectionClosedError`. То же с командами пассивного плеера, кроме `release()`: ему отдавать нечего. Если `release()` выбросил исключение, ничего не меняется: музыка играет, очередь собирается дальше. Если он завершился без ошибки, но связь оборвалась раньше ответа сервера, активность отдаётся после переподключения. `activate()` в таком случае нужно вызвать снова.

**Истёк токен и устройство вытеснено.** В обоих случаях `connect()` завершается с ошибкой и сам больше не подключается. Плеер после этого можно запустить снова, создавать новый не нужно:

``` python
import threading
from yandex_music.exceptions import YnisonServerError, YnisonUnauthorizedError

stopping = threading.Event()


def run_forever(player, get_new_token):
    while not stopping.is_set():
        try:
            player.connect()
            return
        except YnisonUnauthorizedError:
            player.update_token(get_new_token())
            stopping.wait(5)
        except YnisonServerError as error:
            if error.go_away_seconds is None:
                raise
            stopping.wait(error.go_away_seconds)
```

``` python
import asyncio
from yandex_music.exceptions import YnisonServerError, YnisonUnauthorizedError


async def run_forever_async(player, get_new_token):
    while True:
        try:
            await player.connect()
            return
        except YnisonUnauthorizedError:
            player.update_token(await get_new_token())
            await asyncio.sleep(5)
        except YnisonServerError as error:
            if error.go_away_seconds is None:
                raise
            await asyncio.sleep(error.go_away_seconds)
```

`get_new_token` пишете вы: библиотека токены не обновляет. Пауза в 5 секунд нужна, чтобы не слать запросы подряд, если новый токен тоже не подошёл. Чтобы остановить плеер, вызовите `stopping.set()` и `player.disconnect()`, а в асинхронной программе отмените задачу.

- После {class}`~yandex_music.exceptions.YnisonUnauthorizedError` звук не прерывается, а правки сохраняются до следующего `connect()`.
- После {class}`~yandex_music.exceptions.YnisonDeviceDisplacedError` плеер вызывает `stop()`: воспроизведение принадлежит новому подключению. Сервер просит подождать, обычно час, это время лежит в `go_away_seconds`.

```{warning}
Повторное подключение с тем же `device_id` вытеснит того, кто вытеснил вас. Если одну программу запускают на нескольких машинах с одним токеном, задайте каждой свой постоянный `device_id`, иначе они будут отключать друг друга. См. [«Идентификатор устройства»](#идентификатор-устройства).
```

## Версия протокола

Ynison работает по двум версиям протокола. Клиенты и плееры по умолчанию подключаются по первой, другую выбирает параметр `protocol`:

- `'v1'`: первая версия, по умолчанию.
- `'v2'`: вторая версия. Если сервер её не принимает, `connect()` завершается с {class}`~yandex_music.exceptions.YnisonProtocolError`.
- `'auto'`: начинает со второй версии и переходит на первую, если этого требует сервер, например когда активное устройство работает по первой. Переход возможен и посреди сессии. Команда, про которую сервер сообщил, что не применил её, повторяется вместе с отправленными после неё. Если сервер не назвал такую команду, про каждую команду без ответа приходит ошибка в `on_error`. Отправленные больше 5 секунд назад считаются доставленными, об их потере клиент не узнает: сервер второй версии не подтверждает успешное изменение состояния. То же относится к командам старше 256 последних. На вторую версию клиент вернётся только после нового `connect()`.

``` python
from yandex_music.ynison import YnisonClient
from yandex_music.ynison.playback import Source

with YnisonClient(token, protocol='v2').session() as client:
    print(client.playback_state.current_item)
    client.start(Source.album('12345'))
```

```{warning}
Вторая версия экспериментальная, и протокол может измениться. Для `YnisonPlayer` и `YnisonPlayerAsync` надёжнее первая версия.
```

Чем отличается вторая версия:

- Состояние доступно только через `playback_state` и события `on_playback`, `on_queue`, `on_devices`, `on_active_device`. `on_state` не вызывается, `latest_state`, `current_playable` и `active_device` равны `None`, `state` и `send()` выбрасывают {class}`~yandex_music.exceptions.YnisonUnsupportedError`.
- `start(source)` работает без `queue_provider`, если играет другое устройство: треки находит оно.
- Готовую очередь нельзя запустить на другом устройстве, `play_queue(queue)` работает только на своём плеере.
- Название и обложка приходят только для текущего трека очереди. У остальных треков, полученных с другого устройства, `title` пустой, и когда такой трек начинает играть ваш плеер, пульты не видят названия. Узнайте его через API и передайте в `report_track_info(item, title, cover_url)`. Для очередей из `QueueBuilder` и `QueueItem.from_track` это не нужно: название в них уже есть.
- Очередь неизвестного библиотеке типа видна как `QueueType.UNKNOWN`. Управлять ей на своём плеере нельзя, команды выбрасывают {class}`~yandex_music.exceptions.YnisonUnsupportedError`. Запустить вместо неё новую очередь можно.
- Неизвестная команда или неизвестный режим повтора и перемешивания от другого устройства не выполняется, ошибка приходит в `on_error`.
- Доступны типы подключения `PRIVATE_GROUP` и `SPECTATOR`, см. {class}`~yandex_music.ynison.playback.ConnectionType`.

Что умеет текущее подключение, показывает свойство `capabilities`.

## Неизвестные поля

Поля от сервера, которых нет в моделях, не теряются: библиотека вернёт их серверу вместе с остальным состоянием. Чтобы узнать о них, включите `report_unknown_fields`, как у {class}`~yandex_music.Client`:

``` python
client = YnisonClient(token, report_unknown_fields=True)
```

В лог попадёт отчёт с моделью, именами полей и их структурой, без значений. Он пишется один раз за процесс на модель и набор полей. Чтобы получать отчёты самому, вместе с `report_unknown_fields=True` передайте в `on_schema_mismatch` обычную функцию, не корутину. Она принимает {class}`~yandex_music.utils.schema_mismatch.SchemaMismatch`, а ошибка в ней не прерывает соединение. Параметры есть у `YnisonClient`, `YnisonPlayer` и их async-вариантов.

Перед публикацией просмотрите отчёт: если сервер использует идентификаторы как ключи словаря, они могут попасть в него как имена полей.

## Идентификатор устройства

Каждый клиент подключается к Ynison как отдельное устройство со своим `device_id`. **Один `device_id` может использоваться только одним живым подключением**: если подключиться второй раз с тем же идентификатором, сервер закроет первое соединение, и оно завершится с {class}`~yandex_music.exceptions.YnisonDeviceDisplacedError`.

По умолчанию `device_id` не случайный, а вычисляется из токена. Поэтому повторные запуски скрипта не плодят новые устройства в сессии. Функции `simple` и `simple_async` используют свой отдельный идентификатор по умолчанию и не вытесняют долгоживущий `YnisonClient`. Чтобы держать несколько подключений одновременно, передайте каждому свой `device_id`, например {func}`messages.generate_device_id() <yandex_music.ynison.messages.generate_device_id>`.

## Ошибки

Все исключения модуля наследуются от {class}`~yandex_music.exceptions.YnisonError`:

| Исключение | Когда выбрасывается |
|------------|---------------------|
| {class}`~yandex_music.exceptions.YnisonTimeoutError` | Сервер не прислал начальное состояние за `timeout` секунд или не ответил при подключении. В `on_error`: сервер не ответил на `activate()`, `release()` или, по первой версии протокола, на запуск очереди. |
| {class}`~yandex_music.exceptions.YnisonConnectionClosedError` | Команда отправлена без соединения, или соединение потеряно и не восстановилось вовремя. |
| {class}`~yandex_music.exceptions.YnisonNoActiveDeviceError` | Команда требует активного (играющего) устройства, а его нет. |
| {class}`~yandex_music.exceptions.YnisonQueueBoundaryError` | `next_track` на последнем треке очереди, `previous_track` на первом или индекс вне очереди. |
| {class}`~yandex_music.exceptions.YnisonConflictError` | Очередь изменило другое устройство раньше вашей правки, или `start` не успел собрать очередь до следующего запуска. Если это выяснилось уже после отправки, ошибка приходит в `on_error`. Туда же, если по второй версии протокола сервер не ответил на запуск очереди. |
| {class}`~yandex_music.exceptions.YnisonUnsupportedError` | Протокол, очередь или устройство не поддерживают это действие, либо для `start` не передан `queue_provider`. |
| {class}`~yandex_music.exceptions.YnisonProtocolError` | Сервер не принимает выбранную [версию протокола](#версия-протокола). |
| {class}`~yandex_music.exceptions.YnisonServerError` | Ошибка, присланная сервером. Атрибуты: `message`, `grpc_code`, `http_code`, `error_code`, `backoff_ms`, `go_away_seconds`. |
| {class}`~yandex_music.exceptions.YnisonUnauthorizedError` | Неверный или истёкший токен (наследник `YnisonServerError`). |
| {class}`~yandex_music.exceptions.YnisonDeviceDisplacedError` | Подключился другой клиент с тем же `device_id` (наследник `YnisonServerError`). |

``` python
from yandex_music.exceptions import YnisonNoActiveDeviceError, YnisonQueueBoundaryError

try:
    client.next_track()
except YnisonQueueBoundaryError:
    print('это последний трек')
except YnisonNoActiveDeviceError:
    print('сейчас ничего не играет')
```

## Состояние и хелперы

Состояние от сервера представлено моделью {class}`~yandex_music.ynison.models.ynison_state.PutYnisonStateResponse`, доступная также под коротким именем `YnisonState` (`from yandex_music.ynison import YnisonState`). Основные модели (`Playable`, `Device`, `PlayerQueue`, `PlayingStatus` и другие) можно импортировать прямо из `yandex_music.ynison.models`.

Модуль {mod}`yandex_music.ynison.utils` содержит хелперы для типовых вычислений над состоянием:

- `get_current_playable(state)`: текущий трек очереди.
- `get_active_device(state)`: активное устройство.
- `get_playback_order(queue)`: порядок воспроизведения с учётом перемешивания.
- `get_neighbour_index(queue, delta)`: индекс следующего или предыдущего трека.
- `get_current_progress_ms(status)`: актуальная позиция трека. Сервер присылает позицию на момент последнего изменения, хелпер досчитывает прошедшее с тех пор время.

``` python
from yandex_music.ynison import utils

with YnisonClient(token).session() as client:
    status = client.state.player_state.status
    print(f'{utils.get_current_progress_ms(status)} / {status.duration_ms} мс')
```

## Запись фреймов

{class}`~yandex_music.ynison.recorder.FrameRecorder` сохраняет обмен с сервером в файл. Идентификаторы, названия, ссылки, длительности и время заменяются на выдуманные, токен не записывается. Остаются строение очереди, индексы, повторы треков, пауза и порядок событий: полный список в описании класса. Файл доступен только владельцу. Перед публикацией записи всё равно просмотрите её.

``` python
from yandex_music.ynison import FrameRecorder

client.record_frames(FrameRecorder('session.jsonl'))
```

Полный интерактивный пример: [удалённый пульт Ynison](examples.ynison_remote.md).

```{eval-rst}
.. grid:: 2
   :gutter: 2

   .. grid-item-card:: :octicon:`broadcast;1em;sd-mr-1` Синхронный клиент
      :link: yandex_music.ynison.client
      :link-type: doc

      ``YnisonClient``: ``session``, ``connect``/``disconnect``, ``pause``/``resume``, ``next_track``/``previous_track``, ``set_volume``, ``on_state``/``on_error``.

   .. grid-item-card:: :octicon:`broadcast;1em;sd-mr-1` Асинхронный клиент
      :link: yandex_music.ynison.client_async
      :link-type: doc

      ``YnisonClientAsync``: тот же интерфейс, операции ввода-вывода являются корутинами.

   .. grid-item-card:: :octicon:`play;1em;sd-mr-1` Синхронный плеер
      :link: yandex_music.ynison.player
      :link-type: doc

      ``YnisonPlayer``: ``activate``/``release``, ``report_progress``, ``report_finished`` и все команды клиента.

   .. grid-item-card:: :octicon:`play;1em;sd-mr-1` Асинхронный плеер
      :link: yandex_music.ynison.player_async
      :link-type: doc

      ``YnisonPlayerAsync``: тот же интерфейс, методы являются корутинами.

   .. grid-item-card:: :octicon:`stack;1em;sd-mr-1` Синхронный сборщик очередей
      :link: yandex_music.ynison.queue_builder
      :link-type: doc

      ``QueueBuilder``: очереди из альбома, плейлиста, артиста и волны.

   .. grid-item-card:: :octicon:`stack;1em;sd-mr-1` Асинхронный сборщик очередей
      :link: yandex_music.ynison.queue_builder_async
      :link-type: doc

      ``QueueBuilderAsync``: тот же интерфейс, методы являются корутинами.

   .. grid-item-card:: :octicon:`graph;1em;sd-mr-1` Синхронный репортёр
      :link: yandex_music.ynison.play_reporter
      :link-type: doc

      ``PlayReporter``: отчёты о прослушивании, по умолчанию выключен.

   .. grid-item-card:: :octicon:`graph;1em;sd-mr-1` Асинхронный репортёр
      :link: yandex_music.ynison.play_reporter_async
      :link-type: doc

      ``PlayReporterAsync``: тот же интерфейс, методы являются корутинами.

   .. grid-item-card:: :octicon:`list-unordered;1em;sd-mr-1` Модель воспроизведения
      :link: yandex_music.ynison.playback
      :link-type: doc

      ``PlaybackState``, ``Queue``, ``QueueItem``, ``Source``, ``DeviceProfile``, ``PlayerHandler`` и т.д.

   .. grid-item-card:: :octicon:`tools;1em;sd-mr-1` Хелперы состояния
      :link: yandex_music.ynison.utils
      :link-type: doc

      ``get_current_playable``, ``get_active_device``, ``get_playback_order``, ``get_neighbour_index``, ``get_current_progress_ms``

   .. grid-item-card:: :octicon:`file-code;1em;sd-mr-1` Билдеры сообщений
      :link: yandex_music.ynison.messages
      :link-type: doc

      ``build_full_state_request``, ``build_set_paused_request``, ``build_change_track_request``, ``build_next_track_request``, ``build_previous_track_request``, ``build_set_volume_request``, ``generate_device_id``

   .. grid-item-card:: :octicon:`file-binary;1em;sd-mr-1` Модели
      :link: yandex_music.ynison.models
      :link-type: doc

      Модели: ``YnisonState``, ``Playable``, ``Device``, ``PutYnisonStateRequest``/``Response``, ``PlayingStatus``, ``PlayerQueue`` и т.д.
```

```{eval-rst}
.. toctree::
   :hidden:
   :maxdepth: 1

   yandex_music.ynison.simple
   yandex_music.ynison.simple_async
   yandex_music.ynison.client
   yandex_music.ynison.client_async
   yandex_music.ynison.player
   yandex_music.ynison.player_async
   yandex_music.ynison.queue_builder
   yandex_music.ynison.queue_builder_async
   yandex_music.ynison.wave_queue_source
   yandex_music.ynison.wave_queue_source_async
   yandex_music.ynison.play_reporter
   yandex_music.ynison.play_reporter_async
   yandex_music.ynison.playback
   yandex_music.ynison.utils
   yandex_music.ynison.messages
   yandex_music.ynison.recorder
   yandex_music.ynison.models
```
