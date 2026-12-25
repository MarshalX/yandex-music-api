---
description: "Готовые программы на Python для Яндекс Музыки: консольное радио «Моя волна», пульт и плеер Ynison, поиск, чарт, плейлист дня, авторизация, прокси."
seo_title: "Примеры программ для Яндекс Музыки на Python"
---

# Примеры

Программы можно запускать как есть и брать за основу своих: они опубликованы под [лицензией CC0](https://github.com/MarshalX/yandex-music-api/blob/main/examples/LICENSE.txt). Если вы только начинаете, сначала прочитайте [Быстрый старт](readme.md). Короткие решения частых задач собраны в [рецептах](cookbook.md).

| Пример | Что делает |
|--------|------------|
| [Радио «Моя волна»](examples.wave_radio.md) | Играет волну в консоли, отправляет обратную связь, умеет пропуск и лайки |
| [Плеер Ynison](examples.ynison_player.md) | Делает компьютер устройством Яндекс Музыки, звук играет mpv |
| [Пульт Ynison](examples.ynison_remote.md) | Показывает, что играет, и управляет активным устройством |
| [Поиск](examples.search.md) | Выводит лучший результат и статистику найденного |
| [Чарт](examples.chart.md) | Печатает чарт с изменением позиций |
| [Альбом с треками](examples.get_album_with_tracks.md) | Получает альбом и список его треков |
| [Лайки и дизлайки](examples.like_and_dislike.md) | Ставит и снимает отметки |
| [Обновление плейлиста дня](examples.daily_playlist_updater.md) | Отмечает плейлист дня прослушанным |
| [Авторизация по коду](examples.device_auth.md) | Получает токен через OAuth Device Flow |
| [Прокси](examples.proxy.md) | Подключается через прокси |

```{toctree}
:hidden:

examples.wave_radio.md
examples.ynison_remote.md
examples.ynison_player.md
examples.chart.md
examples.daily_playlist_updater.md
examples.device_auth.md
examples.get_album_with_tracks.md
examples.like_and_dislike.md
examples.proxy.md
examples.search.md
```

Ещё больше примеров в папке [examples](https://github.com/MarshalX/yandex-music-api/tree/main/examples) репозитория.
