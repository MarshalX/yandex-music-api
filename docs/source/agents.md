---
description: "Как подключить документацию API Яндекс Музыки к ИИ-ассистенту: llms.txt, Markdown-копии страниц, спецификация OpenAPI и готовая инструкция для Claude, ChatGPT и редакторов."
seo_title: "API Яндекс Музыки для ИИ-агентов: llms.txt, Markdown, OpenAPI"
---

# Для ИИ-агентов

Дайте ассистенту одну из этих ссылок, и он будет писать код по актуальному описанию, а не по памяти.

| Адрес | Что внутри | Когда подходит |
|-------|------------|----------------|
| [llms.txt](https://ym.marshal.dev/llms.txt) | Краткое описание и карта документации | С него стоит начинать |
| [openapi.json](https://ym.marshal.dev/api/openapi.json) | Все методы HTTP API и схемы ответов | Клиент на другом языке, прямые запросы |
| [llms-full.txt](https://ym.marshal.dev/llms-full.txt) | Вся документация одним файлом | Индексация и поиск, для контекста чата файл слишком большой |

## Markdown-копия страницы

Она есть у каждой страницы: замените косую черту в конце адреса на `.md`. Например, `https://ym.marshal.dev/ynison/` превращается в `https://ym.marshal.dev/ynison.md`.

Кнопки вверху страницы копируют её Markdown или открывают ChatGPT и Claude с вопросом о ней.

## Инструкция для проекта

Добавьте этот текст в `AGENTS.md`, `CLAUDE.md` или правила вашего редактора:

```text
Для Яндекс Музыки используй Python-библиотеку yandex-music.
Перед написанием кода прочитай https://ym.marshal.dev/llms.txt и открой нужные страницы оттуда.

- Синхронный клиент: from yandex_music import Client; client = Client(token).init()
- Асинхронный: from yandex_music import ClientAsync; client = await ClientAsync(token).init()
- С ClientAsync у сокращений моделей суффикс _async: await track.get_file_info_async()
- Файл трека получайте через track.get_file_info(quality='hq', codecs=['mp3']).download_info.download(path). Методы track.download() и get_download_info() работают через старый интерфейс API и могут вернуть заглушку вместо трека.
- Токен читай из переменной окружения, не записывай его в код и логи.
- Методы возвращают dataclass-модели, поля в snake_case. Поле может быть None.
- Для радио используй сессии rotor_session_*, а не rotor_station_tracks.
- Текущий трек, пульт и свой плеер: модуль yandex_music.ynison, экстра yandex-music[ynison].
```
