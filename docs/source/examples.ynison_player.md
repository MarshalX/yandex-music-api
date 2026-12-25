---
description: "Свой плеер Яндекс Музыки на Python и mpv: компьютер появляется в списке устройств."
---

# 🔊 Плеер Ynison на mpv

Пример превращает компьютер в устройство Яндекс Музыки: оно появляется в списке устройств приложения, и музыку на нём можно запускать, переключать и ставить на паузу с телефона. Звук играет [mpv](https://mpv.io), которым пример управляет через его JSON IPC.

Вся работа с Ynison находится в {class}`YnisonPlayer <yandex_music.ynison.player.YnisonPlayer>`, а пример реализует {class}`~yandex_music.ynison.playback.PlayerHandler`. Пауза и громкость, изменённые прямо в mpv, тоже видны в приложении. Подробнее на странице [📡 Ynison](ynison.md).

Нужен Linux или macOS с установленным mpv. Установка библиотеки:
``` bash
pip install -U 'yandex-music[ynison]'
```

Запуск:
``` bash
TOKEN=<ваш токен> python ynison_player.py
```

После запуска выберите устройство «mpv» в приложении Яндекс Музыки.

```{literalinclude} ../../examples/ynison_player.py
:language: python
:caption: examples/ynison_player.py
```
