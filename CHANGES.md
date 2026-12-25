# Список изменений

## Версия 3.3.1

**25.12.2026**

**Поддержка рекламы для аккаунтов без подписки**

**Крупные изменения**

- **Реклама между треками**: свой плеер может уважать бесплатный тариф. Ответ с рекламой на живом сервере не проверялся, его структура может отличаться от описанной ([#787](https://github.com/MarshalX/yandex-music-api/pull/787)):
    - `ads_after_track` сообщает, нужна ли реклама после трека, и возвращает параметры для рекламного модуля Яндекса. Сам ролик библиотека не загружает.
    - `Ad.is_required` определяет по прослушанной доле трека, нужна ли реклама.
    - `ads_save` отправляет отчёт о показе.
    - Новые модели: `AfterTrackAd`, `Ad`, `AfterTrackAdParams`.
    - Описание на странице [«Загрузка треков»](https://ym.marshal.dev/tracks/), раздел «Реклама для аккаунтов без подписки».

**Незначительные изменения и/или исправления**

- `rotor_station_settings2` без `language` отправляет `any`. Раньше метод незаметно переключал волну на `not-russian` и убирал из неё русскую музыку ([#786](https://github.com/MarshalX/yandex-music-api/pull/786)).
- Пример `examples/ynison_player.py` загружает треки через `get-file-info`. Старый метод API некоторым аккаунтам отдаёт короткую заглушку вместо трека ([#786](https://github.com/MarshalX/yandex-music-api/pull/786)).
- В описании `after_track` уточнено, что метод возвращает только шоты ([#787](https://github.com/MarshalX/yandex-music-api/pull/787)).

**Что может задеть при обновлении**

- Если вы вызываете `rotor_station_settings2` без `language` и хотите прежнее поведение, передайте `language='not-russian'` ([#786](https://github.com/MarshalX/yandex-music-api/pull/786)).

**Ведение проекта**

- Справочник OpenAPI: 300 методов на 292 эндпоинтах и 520 схем ([#787](https://github.com/MarshalX/yandex-music-api/pull/787)).
- Проверки журнала в тестах Ynison больше не зависят от чужих записей ([#787](https://github.com/MarshalX/yandex-music-api/pull/787)).

## Версия 3.3.0

**25.12.2026**

**Свой плеер Ynison, потоковая загрузка треков и 148 новых методов API**

**Крупные изменения**

- **Свой плеер Ynison**: `YnisonPlayer` и `YnisonPlayerAsync` превращают программу в устройство, на котором можно слушать музыку из приложений Яндекса ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)):
    - Звук играет ваш код через `PlayerHandler`. Библиотека хранит очередь, выбирает следующий трек, сообщает о состоянии серверу и переподключается. При обрыве связи звук не прерывается.
    - О том, что происходит со звуком, приложение сообщает методами `report_progress`, `report_paused`, `report_playing`, `report_finished`, `report_volume` и `report_error`.
    - `activate` забирает воспроизведение на это устройство, `release` отдаёт.
    - Описание на странице [Ynison](https://ym.marshal.dev/ynison), пример с mpv в `examples/ynison_player.py`.
- **Управление очередью и воспроизведением** в `YnisonClient` и `YnisonClientAsync` ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)):
    - Новые методы `play`, `seek`, `set_speed`, `play_index`, `set_repeat`, `set_shuffle`, `add_tracks`, `remove_items`, `move_item`, `play_queue`, `start` и `transfer_to`.
    - Для `start` нужен `queue_provider`, который собирает очередь из источника, например `QueueBuilder`.
    - Правки очереди принимают `expected`. Если очередь успела измениться, выбрасывается `YnisonConflictError`.
    - Свойства `playback_state`, `connection_state` и `capabilities` не зависят от версии протокола. Новые слушатели: `on_playback`, `on_queue`, `on_devices`, `on_active_device` и `on_connection`.
- **Сборка очередей и волна**: `QueueBuilder` и `QueueBuilderAsync` собирают очередь из альбома, плейлиста, артиста, похожих треков или волны, волна продолжается сама. Для собственного сборщика есть `WaveQueueSource` и `WaveQueueSourceAsync`. Нейромузыка, FM-радио, видеоклипы и фильтр плейлиста не поддерживаются ([#779](https://github.com/MarshalX/yandex-music-api/pull/779)).
- **Отчёты о прослушивании**: `PlayReporter` и `PlayReporterAsync` сообщают Яндекс Музыке, что слушает пользователь плеера. По умолчанию выключены. Отчёты меняют историю и рекомендации аккаунта ([#779](https://github.com/MarshalX/yandex-music-api/pull/779)).
- **Экспериментальная поддержка второй версии протокола Ynison**: параметр `protocol` клиентов и плееров принимает `v1`, `v2` и `auto`. По умолчанию используется первая версия. Поддержка второй может измениться ([#776](https://github.com/MarshalX/yandex-music-api/pull/776), [#777](https://github.com/MarshalX/yandex-music-api/pull/777)):
    - С `auto` клиент переходит на первую версию, если этого требует сервер. Если сервер не принимает вторую версию, с `v2` выбрасывается `YnisonProtocolError`.
    - Состояние доступно через `playback_state` и новые слушатели. `on_state` не вызывается, `latest_state` равен `None`, `state` и `send` выбрасывают `YnisonUnsupportedError`.
- **Потоковая загрузка треков**: `FileDownloadInfo.stream` и `stream_async` отдают файл частями с любого байта ([#762](https://github.com/MarshalX/yandex-music-api/pull/762)):
    - Файлы в `encraw` расшифровываются на лету. Для этого нужен `yandex-music[crypto]`.
    - После обрыва связи загрузка продолжается с того же байта, устаревшая ссылка обновляется.
    - `get_size` и `get_size_async` возвращают размер файла, не загружая его.
- **148 новых методов клиента** и более 270 новых моделей. Структура ответа части методов может отличаться от описанной, это указано в их [документации](https://ym.marshal.dev/):
    - Воспроизведение, треки и позиции прослушивания ([#763](https://github.com/MarshalX/yandex-music-api/pull/763)): `streams_progress_mark_album_finished`, `streams_progress_mark_album_unfinished`, `streams_progress_mark_finished`, `streams_progress_mark_unfinished`, `streams_progress_save_current`, `streams_progress_sync`, `lyric_views`, `plays`, `track_v2`, `tracks_availability`, `tracks_availability_sync`, `tracks_file_info_batch`, `tracks_file_info_v2`, `tracks_file_info_v2_batch`, `tracks_similar_entities`, `tracks_v2`.
    - Библиотека, лайки, поиск и плейлисты, в том числе история поиска и загрузка своей обложки плейлиста ([#764](https://github.com/MarshalX/yandex-music-api/pull/764)): `collection_sync`, `library_all_ids`, `users_dislikes_clips_add`, `users_likes_albums_page`, `users_likes_artists_page`, `users_playlists_change_position`, `users_playlists_cover_clear`, `users_playlists_cover_upload`, `search_feedback`, `search_instant_mixed`, `search_q2v_suggestions_feedback`, `users_search_history`, `users_search_history_clear`.
    - Загрузка своих треков ([#765](https://github.com/MarshalX/yandex-music-api/pull/765)): `ugc_track_change`, `ugc_upload_file`, `ugc_upload_url`.
    - Подкасты, аудиокниги и другое немузыкальное ([#766](https://github.com/MarshalX/yandex-music-api/pull/766)): `albums_chart`, `non_music_book_about`, `non_music_bookshelf`, `non_music_catalogue`, `non_music_category`, `non_music_category_albums`, `non_music_compilation`, `non_music_continue_listen`, `non_music_editorial_albums`, `non_music_editorial_playlists`, `non_music_episode_about`, `non_music_liked`, `non_music_new_episodes`, `non_music_podcast_about`, `non_music_recently_played`, `podcasts_chart`, `podcasts_chart_category`.
    - Детский раздел ([#767](https://github.com/MarshalX/yandex-music-api/pull/767)): `children_landing_catalogue`, `children_landing_category`, `children_landing_category_albums`, `children_landing_compilation`, `children_landing_editorial_albums`, `children_landing_editorial_playlists`, `kids_liked_albums`, `kids_liked_playlists`, `kids_liked_tracks`.
    - Витрина, лента, итоги года, промо и слова ([#768](https://github.com/MarshalX/yandex-music-api/pull/768), [#774](https://github.com/MarshalX/yandex-music-api/pull/774)): `player_informers`, `feed_playlist_seen`, `feed_promotion`, `feed_wizard_artists`, `feed_wizard_entry_block`, `feed_wizard_finish`, `feed_wizard_genres`, `infinite_feed`, `landing_block_entities`, `landing_promo_preview`, `landing_skeleton`, `landing_special_header`, `landing_tag_block_entities`, `personal_top_artists`, `top_by_genre`, `promo_album`, `promo_block_banners`, `promo_cards`, `promo_feedback`, `recap_artist`, `recap_kids`, `recap_podcast`, `recap_special`, `recap_user`, `track_filter`, `track_filters`, `wheel`, `wheel_feedbacks`, `words_big_cards`, `words_cards`, `words_cards_feedback`.
    - Карточки альбомов, артистов, концертов и аккаунта ([#769](https://github.com/MarshalX/yandex-music-api/pull/769)): `account_about`, `account_family_accept_invite`, `account_family_invite_info`, `albums_donation`, `albums_external_streaming_links`, `albums_related_content`, `artists_familiar_you`, `artists_familiar_you_info`, `artists_player_info`, `artists_similar_block`, `concerts_by_artists`, `concerts_details`, `disclaimers`, `playlist_search_tracks`.
    - Динамические страницы ([#770](https://github.com/MarshalX/yandex-music-api/pull/770)): `dynamic_pages_main_page_communication`, `dynamic_pages_promo_code_consume`, `dynamic_pages_promo_code_status`, `dynamic_pages_screen`, `dynamic_pages_splash`, `dynamic_pages_trigger`, `dynamic_pages_trigger_action`, `dynamic_pages_trigger_action_v2`, `dynamic_pages_trigger_action_v3`, `dynamic_pages_trigger_shown`, `dynamic_pages_trigger_shown_v2`, `dynamic_pages_trigger_shown_v3`, `dynamic_pages_triggers`, `dynamic_pages_triggers_v2`, `dynamic_pages_triggers_v3`.
    - Волны и совместные комнаты ([#771](https://github.com/MarshalX/yandex-music-api/pull/771)): `rotor_cache_recommendation`, `rotor_offline_recommender`, `rotor_session_info`, `collection_waves`, `collection_waves_like`, `collection_waves_unlike`, `wave_animations`, `wave_button_personal_collection`, `wave_share`, `wave_share_create`, `waves_batch`, `wave_room`, `wave_room_create`, `wave_room_enter`, `wave_room_exit`, `wave_room_rename`, `wave_room_resolve`, `wave_rooms`.
    - Эфирное радио ([#772](https://github.com/MarshalX/yandex-music-api/pull/772)): `radio_region`, `radio_regions`, `radio_user_region`.
    - Выбор любимых исполнителей ([#773](https://github.com/MarshalX/yandex-music-api/pull/773)): `wizard_close`, `wizard_finish`, `wizard_initial_artists`, `wizard_like`, `wizard_similar_artists`, `wizard_similar_artists_by_tap`, `wizard_status`, `wizard_unlike`.
    - Содержимое блоков скелетонов ([#775](https://github.com/MarshalX/yandex-music-api/pull/775)): `skeleton_block` и сокращения `SkeletonSource.fetch_block`, `fetch_block_async`. Класс результата зависит от блока, незнакомый блок возвращается как `SkeletonUnknownBlock` с исходным ответом в `data`.

**Незначительные изменения и/или исправления**

- `Track.download`, `download_bytes` и их асинхронные версии с токеном загружают MP3 в 192 и 320 кбит/с через `get-file-info`. Старый метод API некоторым аккаунтам отдаёт короткую заглушку вместо трека. Без токена и для AAC загрузка работает по-прежнему ([#784](https://github.com/MarshalX/yandex-music-api/pull/784)).
- Клиент Ynison больше не перестаёт получать обновления из-за незнакомого значения перечисления или кадра, который не удалось разобрать: такой кадр пропускается и передаётся в `on_error`. Незнакомые поля сохраняются и возвращаются серверу ([#760](https://github.com/MarshalX/yandex-music-api/pull/760)).
- Добавлены новые поля сообщений Ynison ([#760](https://github.com/MarshalX/yandex-music-api/pull/760)):
    - `PlayerQueueQueueWaveQueueEntityOptionsAlbumId`: `album_type`.
    - `PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource`: `source_track`.
    - `PlayerQueueQueueWaveQueueEntityOptionsWaveSession`: `seeds`.
- `YnisonClient`: `update_token` заменяет токен без пересоздания клиента, `previous_track` принимает `force` (с `force=False` трек, который играет дольше 3,5 секунды, перематывается в начало), `record_frames` записывает кадры в файл с заменой личных данных, `report_unknown_fields` включает отчёты о неизвестных полях ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).
- Новые исключения `YnisonUnsupportedError` и `YnisonConflictError` ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).
- Минимальная версия `websockets` для `[ynison]` поднята до 13.1: в 13.0 синхронный клиент мог зависнуть при подключении ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).
- Добавлены новые поля от API:
    - `Album`: `album_type`, `content_restrictions`, `duration_left`, `block_entity_data_id` ([#766](https://github.com/MarshalX/yandex-music-api/pull/766)).
    - `Concert`: `rank` ([#769](https://github.com/MarshalX/yandex-music-api/pull/769)).
    - `Disclaimer`: `modal` ([#769](https://github.com/MarshalX/yandex-music-api/pull/769)).
    - `FileDownloadInfo`: `r128` ([#762](https://github.com/MarshalX/yandex-music-api/pull/762)).
    - `Playlist`: `personal_data`, `duration_left`, `block_entity_data_id` ([#766](https://github.com/MarshalX/yandex-music-api/pull/766)).
    - `SimilarEntityData`: `artist` ([#763](https://github.com/MarshalX/yandex-music-api/pull/763)).
    - `SkeletonBlockData`: `description`, `cover_style`, `anchor_id`, `banner_id`, `screen_id`, `size`, `show_condition`, `blocks`, `playlist_type`, `cover` ([#768](https://github.com/MarshalX/yandex-music-api/pull/768)).
    - `StationResult`: `agent` ([#766](https://github.com/MarshalX/yandex-music-api/pull/766)).
    - `Status`: `masterhub` ([#769](https://github.com/MarshalX/yandex-music-api/pull/769)).
    - `Track`: `content_restrictions` ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
    - `TrackShort`: `content_restrictions` ([#775](https://github.com/MarshalX/yandex-music-api/pull/775)).
- `SessionEvent`: новые поля `from_` и `track_length_seconds` ([#779](https://github.com/MarshalX/yandex-music-api/pull/779)).
- Поля `StationResult.settings`, `StationResult.settings2` и `StationResult.ad_params` стали необязательными ([#766](https://github.com/MarshalX/yandex-music-api/pull/766)).
- `Tag`: новые методы `get_og_image_url`, `download_og_image`, `download_og_image_bytes` и их асинхронные версии ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- `TagResult`: новое свойство `playlist_ids`, методы `fetch_playlists` и `fetch_playlists_async` ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- `Difference.add_insert` принимает `TrackId`, `TrackShort` и строку `id:album_id`, по одному и списком. Несколько вставок с одним `at` объединяются в одну операцию, раньше сервер их отклонял ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- Сообщение `InvalidBitrateError` называет кодек и битрейт ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- В описание `rotor_station_settings2` добавлено значение языка `without-words` ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- `landing` больше не передаёт чужой идентификатор пользователя ([#768](https://github.com/MarshalX/yandex-music-api/pull/768)).
- Ответ API с массивом в корне больше не теряется, ответ 204 без тела не считается ошибкой ([#761](https://github.com/MarshalX/yandex-music-api/pull/761)).
- `Clip.clip_id` заполняется и для клипов из блоков, где идентификатор приходит в поле `id` ([#775](https://github.com/MarshalX/yandex-music-api/pull/775)).
- `ClientAsync.after_track` без `prev_track_id`, `ClientAsync.metatag` и `ClientAsync.metatag_playlists` с `with_likes_count` больше не падают с `TypeError` ([#763](https://github.com/MarshalX/yandex-music-api/pull/763)).
- `Request.post` принимает `bytes`, `headers` и `allow_empty`, новый метод `Request.upload` отправляет файл ([#761](https://github.com/MarshalX/yandex-music-api/pull/761), [#770](https://github.com/MarshalX/yandex-music-api/pull/770)).
- Новый класс `TrackDecryptor` для последовательной расшифровки с любого байта ([#762](https://github.com/MarshalX/yandex-music-api/pull/762)).

**Что может задеть при обновлении**

- Новые поля моделей стоят перед `client`. Если вы создаёте модели сами, передавайте `client` по имени.
- `client.request.get` возвращает массив из корня ответа, раньше возвращал `None` ([#761](https://github.com/MarshalX/yandex-music-api/pull/761)).
- Текст `InvalidBitrateError` изменился, класс прежний ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- `Difference.add_insert` выбрасывает `IdMissingError`, если номер трека или альбома неизвестен ([#780](https://github.com/MarshalX/yandex-music-api/pull/780)).
- `Track.download` и `download_bytes` при загрузке MP3 с токеном больше не заполняют `Track.download_info`. Если нужен список вариантов, вызовите `get_download_info` ([#784](https://github.com/MarshalX/yandex-music-api/pull/784)).
- Загрузка через `FileDownloadInfo` без единой ссылки завершается `YandexMusicError` до запроса ([#762](https://github.com/MarshalX/yandex-music-api/pull/762)).
- Незнакомое строковое значение перечисления Ynison даёт `UnknownEnumValue` вместо `ValueError`, а `to_dict` сообщений включает незнакомые поля. Поле неверного типа вызывает `TypeError` ([#760](https://github.com/MarshalX/yandex-music-api/pull/760)).
- После ошибки перебалансировки клиент Ynison сам подключается заново, раньше соединение оставалось открытым. Число попыток ограничивает `max_reconnect_attempts` ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).
- С `websockets` 13.0 работа с Ynison больше не поддерживается ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).
- `next_track` и сразу `previous_track` на пульте теперь проходят, раньше второй вызов мог завершиться `YnisonQueueBoundaryError` ([#777](https://github.com/MarshalX/yandex-music-api/pull/777)).

**Ведение проекта**

- В документации описаны свой плеер Ynison, управление очередью, потоковая загрузка и новые разделы моделей ([#781](https://github.com/MarshalX/yandex-music-api/pull/781)).
- README и документация переработаны: добавлены рецепты, страницы о загрузке треков и настройке клиента, волна в своём плеере ([#783](https://github.com/MarshalX/yandex-music-api/pull/783)).
- Документация для ИИ-агентов: `llms.txt`, Markdown-копия каждой страницы, кнопки для ChatGPT и Claude ([#783](https://github.com/MarshalX/yandex-music-api/pull/783)).
- Справочник OpenAPI: 299 методов на 291 эндпоинте и 517 схем ([#781](https://github.com/MarshalX/yandex-music-api/pull/781), [#785](https://github.com/MarshalX/yandex-music-api/pull/785)):
    - Генератор переписан: типы параметров и тел запросов стали точными, указаны обязательные поля, `null` и схемы ответов.
    - Параметры пути теперь в camelCase. Это важно, если вы генерируете свой клиент по спецификации.
    - В примерах кода показаны необязательные аргументы, обновлена страница справочника.
- Внутренние модули больше не попадают в документацию ([#759](https://github.com/MarshalX/yandex-music-api/pull/759)).
- Тесты в CI запускаются параллельно через `pytest-xdist` ([#778](https://github.com/MarshalX/yandex-music-api/pull/778)).

## Версия 3.2.3

**05.12.2026**

**Исправлены расхождения моделей с API**

**Незначительные изменения и/или исправления**

- Поля `Playlist.cover`, `Stats.last_month_listeners_delta` и `Supplement.lyrics` стали необязательными ([#757](https://github.com/MarshalX/yandex-music-api/pull/757)).
- Добавлены новые поля от API ([#757](https://github.com/MarshalX/yandex-music-api/pull/757)):
    - `Album`: `background_video_id`, `background_video_url`.
    - `AlbumActionButton`: `web_url`.
    - `Artist`: `deprecation`, `extra_actions`.
    - `BriefInfo`: `extra_actions`.
    - `Playlist`: `personal_color`.
    - `Track`: `cutout_cover`.
    - `TracksList`: `playlist_uuid`.
    - `UpcomingAlbum`: `content_warning`.
- Новые модели `ArtistDeprecation` и `ArtistExtraAction` ([#757](https://github.com/MarshalX/yandex-music-api/pull/757)).
- Опечатка API `playlistAbsense` больше не попадает в отчёт о расхождениях как неизвестное поле `Playlist` ([#757](https://github.com/MarshalX/yandex-music-api/pull/757)).

## Версия 3.2.2

**11.10.2026**

**Исправлены расхождения моделей с API, структура неизвестных полей в отчётах**

**Незначительные изменения и/или исправления**

- В отчёты о расхождениях моделей с API добавлена структура значений неизвестных полей без самих значений, например `list[{id: int, title: str}]`. Доступна в `SchemaMismatch.unknown_field_shapes` ([#749](https://github.com/MarshalX/yandex-music-api/pull/749)).
- Поля `Search.best`, `Search.albums`, `Search.artists`, `Search.playlists`, `Search.tracks`, `Search.videos`, `Search.users`, `Search.podcasts`, `Search.podcast_episodes`, `Playlist.owner`, `MadeFor.case_forms`, `CustomWave.position` и `Station.geocell_icon` стали необязательными ([#750](https://github.com/MarshalX/yandex-music-api/pull/750)).
- Добавлены новые поля от API ([#750](https://github.com/MarshalX/yandex-music-api/pull/750)):
    - `Album`: `background_image_url`, `custom_wave`, `duration_sec`, `has_trailer`, `trailer`, `pager`, `sort_order`.
    - `AlbumActionButton`: `view_browser`.
    - `Artist`: `derived_colors`, `action_button`, `donation_info`, `has_trailer`, `trailer`.
    - `BriefInfo`: `action_button`, `background_image_url`, `background_video_id`, `background_video_url`, `bandlink_scanner_link`, `clips`, `custom_wave`, `has_trailer`, `links`, `upcoming_album`.
    - `CustomWave`: `square_agent_animation`.
    - `Playlist`: `action_button`, `artist_playlist_type`, `child_content`, `derived_colors`, `made_for_user`.
    - `Search`: `clips` (новый тип результата `clip`), `banner`.
    - `Track`: `chart`, `clip_ids`, `isrc`, `ugc_artist_name`, `podcast_episode_type`, `pub_date`.
    - `TrackShort`: `original_shuffle_index`.
- Новые модели `AlbumTrailerStatus`, `ArtistDonationInfo`, `MadeForUser`, `SearchBanner` и `UpcomingAlbum` ([#750](https://github.com/MarshalX/yandex-music-api/pull/750)).

## Версия 3.2.1

**07.10.2026**

**Исправлены расхождения моделей с API**

**Незначительные изменения и/или исправления**

- Поля `Playlist.made_for`, `Playlist.play_counter`, `Playlist.playlist_absence`, `Subscription.non_auto_renewable_remainder` и `TagResult.tag` стали необязательными ([#746](https://github.com/MarshalX/yandex-music-api/pull/746)).

## Версия 3.2.0

**06.10.2026**

**Справочник API в формате OpenAPI, lossless, выбор JSON библиотеки и отчёты о расхождениях с API**

**Крупные изменения**

- **Справочник API Яндекс Музыки в формате OpenAPI**: [ym.marshal.dev/api](https://ym.marshal.dev/api/) ([#739](https://github.com/MarshalX/yandex-music-api/pull/739)):
    - Открытое описание неофициального API Яндекс Музыки: 150 методов на 144 эндпоинтах и более 220 схем моделей ответов.
    - Интерактивная страница с поиском, описанием параметров, тел запросов и ответов, а также примерами вызова через библиотеку и curl.
    - Каждый метод ссылается на соответствующий метод `Client` в документации библиотеки. Описаны заголовки, которые библиотека отправляет в каждом запросе.
    - Спецификация доступна файлом [openapi.json](https://ym.marshal.dev/api/openapi.json): её можно импортировать в Postman, Insomnia или Bruno и генерировать по ней клиенты на других языках.
    - Спецификация собирается автоматически из кода библиотеки скриптом `docs/generate_openapi.py` и обновляется вместе с ней.
- **Треки в lossless качестве** ([#731](https://github.com/MarshalX/yandex-music-api/pull/731)):
    - Новый метод клиента `tracks_file_info` (качество `lossless`, `hq`, `nq`, выбор кодеков и способа доставки `raw` или `encraw`) и сокращения `Track.get_file_info`, `get_file_info_async`.
    - Новые модели `FileInfo` и `FileDownloadInfo` с методами `download`, `download_bytes` и их асинхронными версиями.
    - Файлы в `encraw` расшифровываются при загрузке через `yandex_music.utils.decrypt`. Зависимость устанавливается через `pip install yandex-music[crypto]`.
- **Выбор JSON библиотеки** ([#738](https://github.com/MarshalX/yandex-music-api/pull/738)):
    - Вся сериализация и десериализация (ответы API, тела запросов, `to_json` моделей, фреймы Ynison) идёт через протокол `JsonBackend` из модуля `yandex_music.utils.json_backend`.
    - Из коробки поддерживаются `orjson`, `pydantic-core`, `ujson` и стандартный `json`. По умолчанию выбирается самая быстрая из установленных. Экстры `orjson`, `pydantic-core` и `ujson`.
    - Библиотеку можно задать для клиента параметром `json_backend` или глобально через `set_default_json_backend`, а также подключить свою, реализовав `loads` и `dumps`.
- **Отчёты о расхождениях моделей с API** ([#740](https://github.com/MarshalX/yandex-music-api/pull/740)):
    - Отсутствующее или равное `null` обязательное поле больше не вызывает ошибку: поле получает `None`, а в лог один раз на модель и набор полей пишется предупреждение со ссылкой на заполненный issue.
    - Новые параметры клиента `strict` (вызывать `SchemaMismatchError` вместо предупреждения) и `on_schema_mismatch` (свой обработчик отчёта `SchemaMismatch`). `report_unknown_fields=True` добавляет в отчёт неизвестные поля.
    - Новый модуль `yandex_music.utils.schema_mismatch`, исключение `SchemaMismatchError`, новый шаблон issue.
- Пакет помечен как типизированный (`py.typed`, PEP 561), аннотации типов во всей библиотеке проверяются в строгом режиме ([#734](https://github.com/MarshalX/yandex-music-api/pull/734)).
- Вложенные модели десериализуются автоматически по аннотациям полей, ручные переопределения `de_json` удалены ([#736](https://github.com/MarshalX/yandex-music-api/pull/736)).

**Незначительные изменения и/или исправления**

- Поле `User.login` стало необязательным, сравнение пользователей идёт только по `uid` ([#733](https://github.com/MarshalX/yandex-music-api/pull/733)).
- Улучшено отображение моделей в документации ([#737](https://github.com/MarshalX/yandex-music-api/pull/737)).

**Ведение проекта**

- Добавлена строгая проверка типов `pyrefly` в CI ([#734](https://github.com/MarshalX/yandex-music-api/pull/734)).
- Обновлён Ruff, включены все правила линтера ([#735](https://github.com/MarshalX/yandex-music-api/pull/735)).

## Версия 3.1.0

**05.10.2026**

**Поддержка Ynison, сессий радио и генеративных станций**

**Крупные изменения**

- **Поддержка Ynison**: новый модуль `yandex_music.ynison` синхронизирует состояние плеера между устройствами и управляет воспроизведением удалённо. Зависимости устанавливаются через `pip install yandex-music[ynison]` ([#716](https://github.com/MarshalX/yandex-music-api/pull/716), [#717](https://github.com/MarshalX/yandex-music-api/pull/717), [#726](https://github.com/MarshalX/yandex-music-api/pull/726)):
    - Простые интерфейсы `simple` и `simple_async` для разовых действий: `get_state`, `get_current_track`, `get_devices`, `get_active_device`, `pause`, `resume`, `next_track`, `previous_track`, `set_volume`.
    - Долгоживущие клиенты `YnisonClient` и `YnisonClientAsync` на постоянном соединении: методы `pause`, `resume`, `next_track`, `previous_track`, `set_volume(volume, target_device_id=None)`, свойства `state`, `latest_state`, `current_playable`, `active_device`, `device_id`, `is_running`, подписки `on_state`, `on_error` и `remove_listener`.
    - Параметры клиентов `device_title` (название устройства для других клиентов) и `max_reconnect_attempts`. Идентификатор устройства по умолчанию вычисляется из токена, поэтому повторные запуски не создают новые устройства в сессии.
    - Автоматическое переподключение при обрыве соединения с паузами по рекомендациям сервера и keepalive-пингами по его параметрам.
    - Переключение треков учитывает перемешивание очереди, позиция трека при паузе и продолжении сохраняется.
    - Модуль `yandex_music.ynison.utils` с хелперами `get_current_playable`, `get_active_device`, `get_playback_order`, `get_neighbour_index`, `get_current_progress_ms`. Короткое имя `YnisonState` для полного состояния.
    - Исключения `YnisonTimeoutError`, `YnisonConnectionClosedError`, `YnisonNoActiveDeviceError`, `YnisonQueueBoundaryError`, `YnisonServerError` (с атрибутами `message`, `grpc_code`, `http_code`, `error_code`, `backoff_ms`, `go_away_seconds`) и его наследники `YnisonUnauthorizedError`, `YnisonDeviceDisplacedError`.
- **Сессии радио, волны и генеративные станции** ([#722](https://github.com/MarshalX/yandex-music-api/pull/722)):
    - Новый миксин `RotorSessionsMixin`: `rotor_session_new`, `rotor_session_clone`, `rotor_session_tracks`, `rotor_session_feedback` и хелперы `rotor_session_feedback_radio_started`, `rotor_session_feedback_track_started`, `rotor_session_feedback_track_finished`, `rotor_session_feedback_skip`, а также `rotor_session_feedbacks`, `rotor_sessions_feedbacks`, `rotor_combined_session_new`, `rotor_combined_session_next`, `rotor_combined_session_landing`.
    - Новый миксин `WaveMixin`: `rotor_wave_last`, `rotor_wave_last_reset`, `rotor_wave_settings`.
    - Генеративные станции в `RadioMixin`: `rotor_station_stream`, `rotor_station_stream_feedback`.
    - Новые модели: `RotorSeed`, `RotorSession`, `RotorSessionTracks`, `TrackParameters`, `SessionEvent`, `SessionPlayable`, `SessionFeedback`, `SessionFeedbacks`, `CombinedSession`, `CombinedSessionItem`, `CombinedSessionLanding`, `CombinedSessionQueueItem`, `GenerativeStream`, `GenerativeStreamData`, `GenerativeStreamInfo`, `GenerativeStreamFeedback`, `WaveSettings`, `WaveSettingsBlock`, `WaveDefaultStation`.
    - Новые поля в существующих моделях: `Track.mix_fade`; `Album.cover`, `derived_colors`, `meta_tag_id`, `child_content`; `Sequence.track_parameters`; `Station.special_context`, `listeners`, `login`, `full_name`, `display_name`, `visibility`; `Value.image_url`, `serialized_seed`, `unspecified`; `Wave.station_id`, `id_for_from`, `type`; `R128.important_secs`; `StationTracksResult.radio_session_id`; `InvocationInfo.app_name`; `Status.has_options`; `Account.region_code`, `non_owner_family_member`; `Plus.migrated`.
- Параметр `timeout` у методов загрузки треков: `Track.download`, `download_bytes`, `get_specific_download_info` и `DownloadInfo.get_direct_link`, `download`, `download_bytes` с асинхронными версиями ([#723](https://github.com/MarshalX/yandex-music-api/pull/723)).
- Новые примеры: консольное радио «Моя волна» `examples/wave_radio.py` ([#723](https://github.com/MarshalX/yandex-music-api/pull/723)) и удалённый пульт плеера через Ynison `examples/ynison_remote.py` ([#718](https://github.com/MarshalX/yandex-music-api/pull/718)).

**Незначительные изменения и/или исправления**

- Исправлена отправка обратной связи радио: `rotor_station_feedback` отправляет данные в JSON ([#720](https://github.com/MarshalX/yandex-music-api/pull/720)).
- Исправлена отправка настроек радиостанции: `rotor_station_settings2` отправляет данные в JSON ([#721](https://github.com/MarshalX/yandex-music-api/pull/721)).
- `rotor_station_feedback` принимает `stream_id`, время по умолчанию передаётся в формате ISO 8601 ([#722](https://github.com/MarshalX/yandex-music-api/pull/722)).
- Исправлено падение `rotor_account_status`: поле `Subscription.had_any_subscription` стало необязательным ([#722](https://github.com/MarshalX/yandex-music-api/pull/722)).
- В документацию добавлены страницы «Ynison» и «Радио», исправлена подсветка кода в светлой теме ([#725](https://github.com/MarshalX/yandex-music-api/pull/725)).

**Ведение проекта**

- Сборка пакета переведена с `setup.py` на `pyproject.toml`, зависимости разработки разбиты на группы, проект управляется через uv с lock-файлом `uv.lock`.
- Публикация в PyPI переведена на Trusted Publishing (OIDC) с аттестациями.

## Версия 3.0.0

**18.04.2026**

**Массовое расширение покрытия API, OAuth Device Flow, переход на миксины**

**Переломные изменения**

- Прекращена поддержка `Python 3.7`.
- Асинхронные зависимости (`aiohttp`, `aiofiles`) вынесены в опциональный экстра и теперь устанавливаются через `pip install yandex-music[async]`. Синхронный клиент работает без них.
- Модель `Label` перемещена из подпакета `yandex_music.album` в новый подпакет `yandex_music.label` и расширена полями `description`, `description_formatted`, `image`, `links`, `type`. Публичный импорт `from yandex_music import Label` продолжает работать; сломаются только прямые импорты из подмодуля `yandex_music.album.label`.

**Крупные изменения**

- Добавлена поддержка `Python 3.13` и `Python 3.14`.
- **Поддержка OAuth Device Flow** для получения токена:
    - Новый миксин `DeviceAuthMixin` с методами `request_device_code`, `poll_device_token` и блокирующим хелпером `device_auth` (callback для показа кода, `poll_interval`, `timeout`, `should_cancel`).
    - Новые модели `DeviceCode` и `OAuthToken`, исключение `DeviceAuthError`.
    - Новый пример `examples/device_auth.py` (sync + async), переписанная страница документации по получению токена.
- **Массовое расширение покрытия API**. Добавлено более 70 новых методов клиента и около 90 новых моделей в следующих доменных группах:
    - **Альбомы**: `albums_with_tracks` (перенесён), `albums_disclaimer`, `albums_similar_entities`, `albums_trailer`.
    - **Артисты**: `artists_similar`, `artists_links`, `artists_also_albums`, `artists_discography_albums`, `artists_safe_direct_albums`, `artists_track_ids`, `artists_about`, `artists_clips`, `artists_donation`, `artists_info`, `artists_skeleton`, `artists_trailer`, `artists_disclaimer`. Новые наиболее значимые модели: `ArtistAbout`, `ArtistInfo`, `ArtistSimilar`, `ArtistLinks`, `ArtistDonations`, `ArtistClips`, `ArtistTrailer`, `ArtistSkeleton`, `ArtistConcerts`.
    - **Треки**: `tracks_credits`, `tracks_disclaimer`, `tracks_trailer`, `tracks_full_info`. Новые модели: `Credit`, `Credits`, `Disclaimer`, `ForeignAgent`, `TrackTrailer`, `TrackFullInfo`, `Fade`, `SmartPreviewParams`.
    - **Плейлисты**: `playlist`, `playlist_similar_entities`, `playlists`, `playlists_personal`, `users_playlists_description`, `users_playlists_trailer`, `users_playlists_kinds`. Новые модели: `PlaylistTrailer`, `PlaylistSimilarEntities`, `PlaylistAvailability`, `PlaylistsList`.
    - **Клипы** (новая сущность): `clips`, `clips_will_like`, `clips_credits`, `clips_disclaimer`. Новые модели: `Clip`, `ClipsWillLike`.
    - **Концерты**: `concert_info`, `concert_skeleton`, `concerts_feed`, `concerts_locations`, `concerts_tab_config`, `artists_concerts`. Новые модели: `Concert`, `ConcertInfo`, `ConcertFeed`, `ConcertLocations`, `ConcertTabConfig`, `ConcertSkeleton` и ещё около десятка связанных.
    - **Лейблы** (новая группа): `label`, `label_albums`, `label_artists`. Новые модели: `LabelAlbums`, `LabelArtists`, `AlbumActionButton`.
    - **Метатеги** (новая группа, подборки лендинга): `metatags`, `metatag`, `metatag_albums`, `metatag_artists`, `metatag_playlists`. Около 10 новых моделей в подпакете `yandex_music.metatag`.
    - **История прослушивания** (новая группа): `music_history`, `music_history_items`. Новые модели: `MusicHistory`, `MusicHistoryTab`, `MusicHistoryGroup`, `MusicHistoryItem` и другие.
    - **Предсохранения альбомов** (новая группа): `users_presaves`, `users_presaves_add`, `users_presaves_remove`. Новая модель `Presaves`.
    - **Закреплённые элементы** (новая группа): `pins`, `pin_album`, `unpin_album`, `pin_artist`, `unpin_artist`, `pin_playlist`, `unpin_playlist`, `pin_wave`, `unpin_wave`. Новые модели: `Pin`, `PinData`, `PinsList`.
    - **Лайки и дизлайки**: `users_dislikes_artists`, `users_dislikes_artists_add`, `users_dislikes_artists_remove`, `users_likes_clips`, `users_likes_clips_add`, `users_likes_clips_remove`. Все 20 маршрутов лайков/дизлайков теперь покрыты.
    - **Аккаунт**: `account_experiments_details`. Новые модели: `ExperimentsDetails`, `ExperimentDetail`, `ExperimentDetailValue`.
    - **Прочее**: `ContentRestrictions`, `CoverDerivedColors`, `Wave`, `WaveAgent`, а также скелетоны страниц (общие модели в `yandex_music.skeleton`).
    - В существующие модели (`Track`, `Album`, `Artist`, `Playlist`, `Cover`, `Clip`, `Concert` и др.) добавлены десятки новых полей.
- **Поддержка `orjson`** как опциональной замены `ujson` и стандартного `json` для ускорения сериализации/десериализации.
- `Request` и `RequestAsync` теперь поддерживают HTTP-методы `PUT` и `DELETE`.
- Добавлена статистика прослушиваний исполнителя за месяц.

**Ведение проекта**

- Монолитный `client_async.py` разбит на миксины в `_client_async/`, сгруппированные по доменам API (account, landing, tracks, search, playlists, radio, artists, albums, likes, queue, clips, concerts, credits, disclaimers, labels, metatags, music_history, pins, presaves, device_auth). Публичный API клиента остался прежним.
- Кодогенерация синхронного клиента переведена на `unasync` (вместо собственного генератора). Асинхронная версия теперь первична, синхронная версия автоматически генерируется из `_client_async/`.
- Оптимизирована десериализация моделей: ленивая нормализация ключей `camelCase → snake_case`, устранение лишних аллокаций, `frozenset` для зарезервированных имён, удаление избыточных `.copy()` в `cleanup_data` и `to_dict`.
- Общая логика `Request` вынесена в базовый класс.
- `requests`, `aiohttp` и `aiofiles` импортируются лениво.
- Переработана документация: смена темы на `sphinxawesome_theme`, интеграция `Algolia DocSearch`, добавлены `sitemap.xml`, `OpenGraph`, плоская навигация, витрина моделей с карточками `sphinx-design`, глоссарий, отдельные страницы для каждого миксина клиента, редиректы для совместимости старых URL.

**Незначительные изменения и/или исправления**

- Исправлены `get_page` и `get_page_async` у класса `Search`.
- Исправлен тайпхинт в классе `LandingList`.
- Исправлен метод `de_list` для класса `List`.
- Исправлена отправка `POST` запроса в методах `rotor_station_*`.
- Поле `id` класса `Artist` стало опциональным.
- Поле `uri` класса `Description` стало опциональным.
- Исправлено форматирование документации у класса `Like`.
- Методам `.init()` у `Client` и `ClientAsync` добавлена передача `*args, **kwargs`.
- Добавлена передача `kwargs` в запросы из методов-сокращений скачивания трека.
- Уточнены аннотации типов в миксинах клиента (`TypeGuard`, `Overload`, корректный тип `account_uid`).
- Улучшены аннотации типов во всех моделях.

## Версия 2.2.0

**24.12.2023**

**Крупные изменения**

- Добавлена поддержка `Python 3.12` ([#628](https://github.com/MarshalX/yandex-music-api/pull/628)).
- Добавлен fallback до `None` или пустого списка при данных неправильного типа ([#612](https://github.com/MarshalX/yandex-music-api/pull/612)).
- Обновлён HTTP-заголовок версии приложения ([#592](https://github.com/MarshalX/yandex-music-api/pull/592), [#635](https://github.com/MarshalX/yandex-music-api/pull/635)).

**Незначительные изменения и/или исправления**

- Исправлен метод `fetch_lyrics_async` ([#627](https://github.com/MarshalX/yandex-music-api/pull/627)).
- Исправлен тип поля `items_uri` в классе `Cover` ([#603](https://github.com/MarshalX/yandex-music-api/pull/603)).
- Исправлена аннотация типа `de_list` и тесты на пустой список ([#612](https://github.com/MarshalX/yandex-music-api/pull/612)).

**Ведение проекта**

- Переезд на `ruff` и `ruff format` ([#625](https://github.com/MarshalX/yandex-music-api/pull/625), [#632](https://github.com/MarshalX/yandex-music-api/pull/632)).
- Добавлен GitHub Actions Workflow для проверки актуальности генерируемого кода ([#624](https://github.com/MarshalX/yandex-music-api/pull/624)).
- Упрощены GitHub Actions Workflow ([#623](https://github.com/MarshalX/yandex-music-api/pull/623)).
- Удалено использование dev ветки ([#622](https://github.com/MarshalX/yandex-music-api/pull/622)).
- Улучшены аннотации типов ([#626](https://github.com/MarshalX/yandex-music-api/pull/626)).
- Исправление ошибок в `README` ([#599](https://github.com/MarshalX/yandex-music-api/pull/599), [#629](https://github.com/MarshalX/yandex-music-api/pull/629)).
- Обновлена структура документации ([#633](https://github.com/MarshalX/yandex-music-api/pull/633)).

## Версия 2.1.0

**23.04.2023**

**Переломные изменения**

При работе над [#547](https://github.com/MarshalX/yandex-music-api/issues/547) и
[#550](https://github.com/MarshalX/yandex-music-api/issues/550) 
были удалены `*args` параметры, у методов класса `Client`, которые не имели никакого эффекта. 
Передать через позиционные аргументы что-то в конечный запрос не было возможно. 
Удаление данной конструкции **могло** затронуть код в котором ошибочно передавались лишние аргументы.
При корректном использовании библиотеки новая версия полностью совместима со старым кодом.

**Крупные изменения**

- Добавлена поддержка Python 3.11.
- В модели добавлены методы `download_bytes` и `download_bytes_async`, для получения файлов в виде байтов ([#539](https://github.com/MarshalX/yandex-music-api/issues/539)).
- Добавлен новый метод получения текста и синхронного текста треков ([#568](https://github.com/MarshalX/yandex-music-api/pull/568)).
- Добавлена возможность задать `timeout` по умолчанию для `Client` ([#362](https://github.com/MarshalX/yandex-music-api/issues/362)).
- Использование настройки языка клиента во всех методах ([#554](https://github.com/MarshalX/yandex-music-api/issues/554)).
- Добавлено поле `preview_description` классу `GeneratedPlaylist`.
- Добавлены поля `pretrial_active` и `userhash` классу `Status`.
- Добавлено поле `had_any_subscription` классу `Subscription`.
- Добавлено поле `child` классу `Account`.
- Добавлены новые поля `up_title`, `rup_description`, `custom_name` классу `StationResult`.
- Добавлены новые модели: `CustomWave`, `R128`, `LyricsInfo`.
- Классу `Track` добавлены новые поля: `track_source`, `available_for_options`, `r128`, `lyrics_info`, `track_sharing_flag`.
- Классу `TrackShort` добавлены новые поля: `original_index`.
- Классу `Playlist` добавлены новые поля: `custom_wave`, `pager`.
- Классу `Album` добавлены новые поля: `available_for_options`.
- Поле `cover_white` класса `MixLink` теперь опциональное.

**Незначительные изменения и/или исправления**

- Добавлен генератор Camel Case псевдонимов для методов ([#542](https://github.com/MarshalX/yandex-music-api/issues/542)).
- Добавлен Makefile с сокращениями удобными при разработке библиотеки.
- Добавлено отображение модуля при нахождении неизвестного поля.
- Добавлена поддержка MD файлов для документации.
- Добавлена страница в документацию по получению токена.
- Добавлены примеры в документацию.
- Переделана структура и обновлена документации.
- Исправлен запуск генератора async клиента на Windows.
- Исправлен метод `fetch_tracks_async` у класса `Playlist`.
- Исправлены type hints у декоратора `log`.
- Исправлены type hints для `SearchResult` в классе `Search`.
- Исправлено отображение название класса в `report_unknown_fields_callback`.
- Исправлены методы-сокращения `like` и `dislike` класса `Playlist` ([#516](https://github.com/MarshalX/yandex-music-api/pull/516)).

## Версия 2.0.0

**23.02.2022**

**Поддержка asyncio и модели на dataclasses**

**Переломные изменения**

- Убрана поддержка `Python 3.6`.
- Удалено получение авторизационного токена по логину и паролю (метод `from_credentials` класса `Client`).
- Удалена возможность задать свой обработчик на полученные неизвестные поля от API (аргумент `report_new_fields_callback` конструктора класса `Client`.
- Удалён аргумент `fetch_account_status` из конструктора класса `Client`. Теперь необходимо вызывать метод `init` для получения ID аккаунта который будет использоваться в последующих запросах. В противном случае передача `user_id` при вызове многих методов класса `Client` становится обязательной.
- Исключение `BadRequest` переименовано в `BadRequestError`.
- Исключение `Unauthorized` переименовано в `UnauthorizedError`.
- Исключение `InvalidBitrate` переименовано в `InvalidBitrateError`.
- Исключение `TimedOut` переименовано в `TimedOutError`.
- Свойство `result` класса `Response` удалено. Вместо него добавлен метод `get_result`.
- Свойство `error` класса `Response` удалено. Вместо него добавлен метоl `get_error`.
- В JSON представлении моделей к полям, чьё имя совпадает с именем стандартных функций, больше не добавляется нижнее подчеркивание в конец (пример: `id`, а не `id_`; `max`, а не `max_`). Теперь нижнее подчеркивание добавляется только к зарезервированным словам (пример: `from` будет `from_`).

**Крупные изменения**

- Добавлена асинхронная версия клиента и всех методов-сокращений (класс `ClientAsync`).
- Добавлено новое исключение `NotFoundError` (наследник `NetworkError`). Будет сгенерировано при получении статус кода 404.
- Проект больше не использует `pipenv`.
- Зависимости проекта больше не требуют конкретных версий.
- Для генерации исходных файлов `Sphinx` теперь используется `sphinx-apidoc`.

**Незначительные изменения и/или исправления**

- Исправлена обработка серверных ошибок которые вернулись в отличном от JSON формате.
- Исправлена обработка серверных ошибок метода `search` класса `Client`.
- Предупреждения о пришедших неизвестных полях от API отключены по умолчанию.
- Используется английская локализация `Sphinx`.
- Изменена тема документации.

## Версия 1.0.0

**06.02.2021**

**Стабильная версия библиотеки**

**Переломные изменения**

- Поле `error` класса `Artist` теперь называется `reason`.
- Метод `users_playlists` класса `Client` теперь возвращает один объект плейлиста, когда был передан один `kind`. При передаче списка в `kind` вернётся список плейлистов ([#318](https://github.com/MarshalX/yandex-music-api/issues/318)).
- Поле `labels` класса `Album` теперь может содержать список из строк, а не только список объектов класса `Label`.

**Крупные изменения**

- Добавлены примеры в папку `examples`.
- **Добавлена поддержка рекомендаций для плейлистов ([#324](https://github.com/MarshalX/yandex-music-api/issues/324))**:
  - Добавлен класс `PlaylistRecommendations`.
  - Добавлен метод клиента для получения рекомендаций(`users_playlists_recommendations`).
  - Добавлен метод `get_recommendations` классу `Playlist` для
- **Добавлено получение чартов ([#294](https://github.com/MarshalX/yandex-music-api/issues/294))**:
  - Добавлены новые классы: `ChartInfo`, `ChartInfoMenu`,`ChartInfoMenuItem`.
  - Добавлен метод клиента для получения чарта (`chart`).
- **Добавлена поддержка тегов/подборок ([#192](https://github.com/MarshalX/yandex-music-api/issues/192))**:
  - Добавлены новые классы: `TagResult`, `Tag`.
  - Добавлен новый метод клиента для получения тегов (`tags`).
- **Добавлено присоединение к коллективному плейлисту ([#317](https://github.com/MarshalX/yandex-music-api/issues/317))**:
  - Добавлен новый метод клиента для присоединения(`playlists_collective_join`).
- **Добавлена поддержка очередей прослушивания ([#246](https://github.com/MarshalX/yandex-music-api/issues/246))**:
  - Добавлены новые классы: `Context`, `Queue`, `QueueItem`.
  - Добавлены новые методы в `Client`: `queues_list`, `queue`,`queue_update_position`, `queue_create`.
  - Добавлены поля `track_id` и `from_` в класс `TrackId`.
  - Добавлена возможность смены языка у клиента для ответов от API.
  - Добавлена десериализация любого объекта в `JSON` пригодного для отправки в запросе на Яндекс API.
- **Добавлены следующие методы для `Client`**:
  - `new_releases` – получение полного списка всех новых релизов.
  - `new_playlists` – получение полного списка всех новый плейлистов.
  - `podcasts` – получение подкаста с лендинга.
- **Добавлены новые сокращения в модели**:
  - `download_cover_white`, `download_cover_uri` в `MixLink`.
  - `download_image` в `Promotion`.
  - `artists_name` в `Album` и `Track`.
  - `fetch_track`, `track_full_id` в `TrackId`.
  - `fetch_tracks` в `TracksList`.
  - `insert_track`, `delete_tracks`, `delete` в `Playlist`.
  - `playlist_id`, `fetch_playlist` в `PlaylistId`.
  - `get_current_track` в `Queue`.
  - `fetch_queue` в `QueueItem`.
  - `next_page`, `get_page`, `prev_page` в `Search`.
  - и другие...
- Добавлена поддержка новых типов поиска: подкасты, выпуски, пользователи.
- Добавлен callback для обработки новых полей.
- Добавлена информацию по поводу запуска потока по треку, плейлисту и др.
- Добавлена десериализация `decomposed` у `Artist` ([#10](https://github.com/MarshalX/yandex-music-api/issues/10)).
- Добавлен `__len__` для `TracksList` ([#380](https://github.com/MarshalX/yandex-music-api/issues/380)).
- Добавлены `__iter__`, `__len__` и `__getitem__` для классов представляющих список каких-либо объектов.
- Добавлено сокращение `fetch_tracks` классу `Playlist` для получения треков плейлиста.
- Добавлен метод `get_url` классу `Icon` для получения прямой ссылки на изображение.
- Класс `User` расширен для поддержки поля `user_info` из `Track`(поля `full_name`, `display_name`).
- **Добавлены новые классы по отчётам с Telegram бота ([#306](https://github.com/MarshalX/yandex-music-api/issues/306), [#398](https://github.com/MarshalX/yandex-music-api/issues/398))**:
  - `LandingList`.
  - `RenewableRemainder`.
  - `Alert`.
  - `AlertButton`.
  - `StationData`.
  - `Brand`.
  - `Contest`.
  - `OpenGraphData`.
  - `NonAutoRenewable`.
  - `Operator`.
  - `Deactivation`.
  - `PoetryLoverMatch`.
  - `Deprecation`.
- **Добавлены новые поля классам по отчётам с Telegram бота ([#306](https://github.com/MarshalX/yandex-music-api/issues/306), [#398](https://github.com/MarshalX/yandex-music-api/issues/398))**:
  - `plus` в `Product`.
  - `non_auto_renewable_remainder` в `Subscription`.
  - `og_image` в `Artist`.
  - `meta_type` в `Album`.
  - `advertisement` в `Status`.
  - `best` в `Track`.
  - `offer_id` и `artist_ids` в `Vinyl`.
  - `playlists` в `BriefInfo`.
  - `is_custom` в `Cover`.
  - `play_count`, `recent`, `chart`, `track` в `TrackShort`.
  - `url_part`, `og_title`, `image`, `cover_without_text`, `background_color`, `text_color`, `id_for_from`,`similar_playlists`, `last_owner_playlists` в `Playlist`.
  - `bg_color` в `Chart`.
  - `error` в `Artist`.
  - `substituted`, `matched_track`, `can_publish`, `state`, `desired_visibility`, `filename`, `user_info`, `meta_data` в`Track`.
  - `copyright_name`, `copyright_cline` в `Cover`.
  - `direct` в `DownloadInfo`.
  - `cheapest`, `title`, `family_sub`, `fb_image`, `fb_name`,`family`, `intro_period_duration`, `intro_price`, `start_period_duration`, `start_price`, `licence_text_parts` в `Product`.
  - `storage_dir`, `duplicates` в `Album`.
  - `subscribed` в `ArtistEvent`.
  - `description` в `GeneratedPlaylist`.
  - `genre` в `Event`.
  - `show_in_regions` в `Genre`.
  - `cover_uri` в `MixLink`.
  - `og_description`, `top_artist` в `Playlist`.
  - `full_image_url`, `mts_full_image_url` в `Station`.
  - `coauthors` и `recent_tracks` в `Playlist`.
  - `regions` в `User`.
  - `users`, `podcasts`, `podcast_episodes`, `type_`, `page`, `per_page` в `Search`.
  - `short_description`, `description`, `is_premiere`, `is_banner` в `Like`.
  - `master_info` в `AutoRenewable`.
  - `station_data` и `bar_below` в `Status`.
  - `family_auto_renewable` в `Subscription`.
  - `misspell_result` и `misspell_original` в `Search`.
  - `experiment` в класс `Status`.
  - `operator` и `non_auto_renewable` в `Subscription`.
  - `text_color`, `short_description`, `description`, `is_premiere` и `is_banner` в `Album`.
  - `hand_made_description` в `Artist`.
  - `metrika_id` в `Playlist`.
  - `og_image` в `Tag`.
  - `url` в `Lyrics`.
  - `number`, `genre` в `MetaData`.
  - `poetry_lover_matches` в `Track`.
  - `contest`, `dummy_description`, `dummy_page_description`, `dummy_cover`, `dummy_rollover_cover`, `og_data`, `branding` в `Playlist`.
  - `available_as_rbt`, `lyrics_available`, `remember_position`, `albums`, `duration_ms`, `explicit`, `start_date`, `likes_count`, `deprecation` в `Album`.
  - `lyricist`, `version`, `composer` в `MetaData`.
  - `last_releases` в `BriefInfo`.
  - `ya_money_id` в `Artist` ([#351](https://github.com/MarshalX/yandex-music-api/issues/351), [#370](https://github.com/MarshalX/yandex-music-api/issues/370)).
  - `playlist_uuid` в `Playlist`.
  - `sync_queue_enabled` в `UserSettings`.
  - `background_video_uri`, `short_description`, `is_suitable_for_children` в `Track` ([#376](https://github.com/MarshalX/yandex-music-api/issues/376)).
  - `meta_type`, `likes_count` в `Album` ([#386](https://github.com/MarshalX/yandex-music-api/issues/386)).
  - `deprecation` в `Album`.
  - `available_regions` в `Album`.
  - `type`, `ready` в `Playlist`.
  - `description` в `Supplement`.

**Незначительные изменения и/или исправления**

- **Добавлена опциональность следующим полям**:
  - все поля в `MetaData`.
  - `advertisement` в `Status`.
  - `text_language` в `Lyrics`.
  - `provider_video_id` в `VideoSupplement`.
  - `title` в `VideoSupplement` ([#403](https://github.com/MarshalX/yandex-music-api/issues/403)).
  - `instructions` в `Deactivation` ([#402](https://github.com/MarshalX/yandex-music-api/issues/402)).
  - `id` в `Album` ([#401](https://github.com/MarshalX/yandex-music-api/issues/401)).

- Исправлена десериализация подкастов, эпизодов подкастов и пользователей в лучшем результате поиска.
- Исправлена десериализация альбомов. В зависимости от запроса содержимое лейблов может быть списком объектом или списком строк (в поиске).
- Исправлен выбор настроек радио.
- Исправлены ошибки в документации.
- Протестирована работа на Python 3.9.

## Версия 0.1.1

**25.03.2020**

**Закончено документирование всех классов и основных методов!**

**Переломные изменения**

- **Классы отметок "мне нравится" для альбомов, плейлистов и исполнителей обобщены. Теперь представлены одним классом**.
  - **Удаленные классы**:
    - `ArtistsLikes`.
    - `AlbumsLikes`.
    - `PlaylistsLikes`.
  - Новый класс: `Like` (поле `type` для определения содержимого).
- Изменено название пакета с `status` на `account` ([#195](https://github.com/MarshalX/yandex-music-api/issues/195)).
- **Исправлено выбрасываемое исключение при таймауте**:
  - Прошлое исключение: `TimeoutError` (built-in).
  - Новое исключение: `TimedOut` (`yandex_music.exceptions`).
- Удалены следующие файлы: `requirements.txt`, `requirements-dev.txt`,
  `requirements-docs.txt`.

**Крупные изменения**

- **Добавлено обнаружение новых полей с просьбой сообщить о них ([#216](https://github.com/MarshalX/yandex-music-api/issues/216))**.
  - Добавлена проверка на неизвестные поля.
  - Добавлен вывод отладочной информации в виде warning'a.
  - Добавлен шаблон issue для отправки логов.
- Добавлено поле `type` для класса `SearchResult` для определения типа результата поиска по объекту.
- **Добавлены настройки пользователя ([#195](https://github.com/MarshalX/yandex-music-api/issues/195))**:
  - Добавлен класс `UserSettings`.
  - Добавлен метод для получения своих настроек (`account_settings`).
  - Добавлен метод для получения настроек другого пользователя (`users_settings`).
  - Добавлен метод для изменения настроек (`account_settings_set`).
- **Добавлен возможность получить похожие треки ([#197](https://github.com/MarshalX/yandex-music-api/issues/197))**:
  - Добавлен класс `TracksSimilar` с полями трека и списка похожих треков.
  - Добавлен метод для получения похожих треков (`tracks_similar`).
- **Добавлены шоты от Алисы ([#185](https://github.com/MarshalX/yandex-music-api/issues/185))**:
  - Добавлен метод `after_track` в класс `Client` для получения контента для воспроизведения после трека (реклама, шот).
  - Добавлены методы для загрузки обложки и аудиоверсии шота.
  - **Добавлены новые классы**:
    - `Shot`
    - `ShotData`
    - `ShotEvent`
    - `ShotType`
- Добавлен метод для изменения видимости плейлиста ([#179](https://github.com/MarshalX/yandex-music-api/issues/179)).
- **Добавлена поддержка Яндекс.Радио ([#20](https://github.com/MarshalX/yandex-music-api/issues/20))**:
  - Исправлена отправка фидбека.
  - Написана инструкция по использованию (в доке к методу).
  - Добавлен аргумент для перехода по цепочке треков.
  - Добавлен метод для изменения настроек станции.

**Незначительные изменения и/или исправления**

- Убрано дублирование информации в документации ([#247](https://github.com/MarshalX/yandex-music-api/issues/247)).
- Добавлены новые поля в класс `Track`: `version`, `remember_position` ([#238](https://github.com/MarshalX/yandex-music-api/issues/238)).
- Добавлено исключение `InvalidBitrate` при попытке загрузить недопустимый трек по критериям (кодек, битрейт).
- Исправлено получение прямой ссылки на файл с кодеком AAC ([#237](https://github.com/MarshalX/yandex-music-api/issues/237), [#25](https://github.com/MarshalX/yandex-music-api/issues/25)).
- Исправлено получение плейлиста с Алисой в лендинге ([#185](https://github.com/MarshalX/yandex-music-api/issues/185)).
- Исправлено название поля с ссылкой на источник в классе `Description` (с `url` на `uri`).
- Исправлена десериализация несуществующего исполнителя.
- Добавлено поле `version` в класс `Album` ([#178](https://github.com/MarshalX/yandex-music-api/issues/178)).
- Поле `picture` класса `Vinyl` теперь опциональное.
- Поле `week` класса `Ratings` теперь опциональное.
- Поле `product_id` класса `AutoRenewable` теперь опциональное ([#182](https://github.com/MarshalX/yandex-music-api/issues/182)).
- Правки замечаний по codacy.

## Версия 0.0.16

**29.12.2019**

**Переломные изменения**

- Поле `account` переименовано в `me` и теперь содержит объект `Status`, вместо `Account` ([#162](https://github.com/MarshalX/yandex-music-api/issues/162)).
- Убрано использование зарезервированных имён в аргументах конструкторов (теперь они с `_` на конце). Имена с нижними подчёркиваниями есть как при сериализации так и при десериализации ([#168](https://github.com/MarshalX/yandex-music-api/issues/168)).

**Крупные изменения**

- **Добавлены аннотации типов во всей библиотеке!**

**Незначительные изменения и/или исправления**

- Добавлен аргумент `fetch_account_status` для опциональности получения информации об аккаунте при инициализации клиента ([#162](https://github.com/MarshalX/yandex-music-api/issues/162)).
- Добавлены тесты c передачей пустого словаря в `de_json` и `de_list` ([#174](https://github.com/MarshalX/yandex-music-api/issues/174)).
- Использование `ujson` при наличии, обновлены зависимости ([#161](https://github.com/MarshalX/yandex-music-api/issues/161)).
- Добавлен в зависимости для разработки `importlib_metadata` для  поддержки старых версий (в новой версии `pytest` его больше не используют, в угоду `importlib.metadata` [#pytest-5537](https://github.com/pytest-dev/pytest/issues/5537))) ([#161](https://github.com/MarshalX/yandex-music-api/issues/161)).
- Добавлен в зависимости для разработки `atomicwrites`, который используется `pytest` теперь только на `Windows` - [#pytest-6148](https://github.com/pytest-dev/pytest/pull/6148) ([#161](https://github.com/MarshalX/yandex-music-api/issues/161)).
- Исправлен баг с передачей `timeout` аргумента в аргумент `params` в следующих методах: `artists`, `albums`, `playlists_list` ([#120](https://github.com/MarshalX/yandex-music-api/issues/120)).
- Исправлена инициализация клиента при помощи логина и пароля с использованием прокси ([#159](https://github.com/MarshalX/yandex-music-api/issues/159)).
- Исправлен баг в загрузке обложки альбома.

## Версия 0.0.15

**01.12.2019**

**Переломные изменения**

- У классов `Artist`, `Track` и `Playlist` изменился перечень полей для генерации хеша.

**Крупные изменения**

- **Добавлена возможность выполнять запросы через прокси-сервер для использовании библиотеки на зарубежных серверах ([#139](https://github.com/MarshalX/yandex-music-api/issues/139))**.
  - Добавлен пример использования в `README`.
- **Добавлена обработка капчи при авторизации с возможностью использования callback-функции для её обработки ([#140](https://github.com/MarshalX/yandex-music-api/issues/140))**:
  - **Новые исключения**:
    - **Captcha**:
      - CaptchaRequired.
      - CaptchaWrong.
  - **Новые классы**:
    - CaptchaResponse.
  - **Новые примеры в `README`**:
    - Пример обработки с использованием callback-функции.
    - Пример полностью своей обработки капчи.
- Добавлена документация для класса `Search` ([#83](https://github.com/MarshalX/yandex-music-api/issues/83)).
- **Добавлена возможность получения всех альбомов исполнителя ([#141](https://github.com/MarshalX/yandex-music-api/issues/141))**:
  - **Новые классы**:
    - ArtistAlbums.
  - **Новые методы**:
    - `artists_direct_albums` у `Client`.
    - `get_albums` у `Artist`.
- **Добавлена обработка несуществующего плейлиста ([#147](https://github.com/MarshalX/yandex-music-api/issues/147))**:
  - **Новые классы**:
    - `PlaylistAbsence`.

**Незначительные изменения и/или исправления**

- Исправлен баг с загрузкой файлов ([#149](https://github.com/MarshalX/yandex-music-api/issues/149)).
- Исправлен баг некорректной десериализации плейлиста при отсутствии прав на него ([#147](https://github.com/MarshalX/yandex-music-api/issues/147)).
- Исправлен баг неправильной десериализации треков и артистов у собственных загруженных файлов ([#154](https://github.com/MarshalX/yandex-music-api/issues/154)).

## Версия 0.0.14

**10.11.2019**

**Переломные изменения**

- Практически у всех классов был обновлён список полей участвующих при сравнении объектов.
- Если в атрибутах для сравнения объектов присутствуют списки, то они будут преобразованы к frozenset.
- Убрано конвертирование даты из строки в объект. Теперь все даты представлены строками в ISO формате.
- Классы `AlbumSearchResult`, `ArtistSearchResult`, `PlaylistSearchResult`, `TrackSearchResult`, `VideoSearchResult` были объединены в один – `SearchResult`.

**Крупные изменения**

- Добавлен метод получения треков исполнителя ([#123](https://github.com/MarshalX/yandex-music-api/pull/123)).
- Добавлены классы-обёртки над пагинацией (`Pager`) и списка треков артиста (`ArtistsTracks`).
- Добавлено **554** unit-теста для всех классов-обёрток над объектами API.
- Добавлен codecov и workflows для GitHub Actions.

**Незначительные изменения и/или исправления**

- Поле `cover_uri` класса `Album` теперь опциональное.
- Поле `region` у класса `Account` теперь не обязательное.
- Исправлен баг в `.to_dict()` методе, связанный с десериализацией объектов списков и словарей.
- Исправлен баг в `.to_dict()` методе, связанный с не рекурсивной десериализацией.
- Исправлена десериализация `similar_artists` в `BriefInfo`.
- Исправлен баг с десериализацией `artist` в классе `ArtistEvent`.
- Исправлен баг десериализации списка альбомов и артистов у класса `Track` ([#122](https://github.com/MarshalX/yandex-music-api/pull/122)).
- Исправлена загрузка обложки у трека.
- Исправлены сравнения объектов.
