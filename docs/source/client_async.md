# Асинхронный клиент

Приступив к работе первым делом необходимо создать экземпляр клиента.

Инициализация асинхронного клиента:

``` python
from yandex_music import ClientAsync

client = ClientAsync()
await client.init()

# или

client = await Client().init()
```

После успешного создания клиента вы вольны в выборе необходимого метода из API. Все они доступны у объекта класса `ClientAsync` и описаны ниже. Используйте навигацию из меню справа для быстрого доступа.

**Особенности использования асинхронного клиента**

При работе с асинхронной версией библиотеке стоит всегда помнить
следующие особенности:
- Клиент следует импортировать с названием `ClientAsync`, а не просто `Client`.
- При использовании методов-сокращений нужно выбирать метод с суффиксом `_async`.

Пояснение ко второму пункту:

``` python
from yandex_music import ClientAsync

client = await ClientAsync('token').init()
liked_short_track = (await client.users_likes_tracks())[0]

# правильно
full_track = await liked_short_track.fetch_track_async()
await full_track.download_async()

# НЕПРАВИЛЬНО
full_track = await liked_short_track.fetch_track()
await full_track.download()
```

```{eval-rst}
.. autoclass:: yandex_music.ClientAsync
   :members: __init__, init
   :undoc-members:
   :show-inheritance:
```

<!-- generated-methods -->

## Методы

```{eval-rst}
.. grid:: 2
   :gutter: 2

   .. grid-item-card:: Аккаунт
      :link: yandex_music._client_async.account
      :link-type: doc

      ``account_about``, ``account_experiments``, ``account_experiments_details``, ``account_family_accept_invite``, ``account_family_invite_info``, ``account_settings``, ``account_settings_set``, ``account_status``, ``consume_promo_code``, ``init``, ``permission_alerts``, ``settings``

   .. grid-item-card:: Альбомы
      :link: yandex_music._client_async.albums
      :link-type: doc

      ``albums``, ``albums_donation``, ``albums_external_streaming_links``, ``albums_related_content``, ``albums_similar_entities``, ``albums_trailer``, ``albums_with_tracks``

   .. grid-item-card:: Артисты
      :link: yandex_music._client_async.artists
      :link-type: doc

      ``artists``, ``artists_about``, ``artists_also_albums``, ``artists_brief_info``, ``artists_clips``, ``artists_direct_albums``, ``artists_discography_albums``, ``artists_donation``, ``artists_familiar_you``, ``artists_familiar_you_info``, ``artists_info``, ``artists_links``, ``artists_player_info``, ``artists_safe_direct_albums``, ``artists_similar``, ``artists_similar_block``, ``artists_skeleton``, ``artists_track_ids``, ``artists_tracks``, ``artists_trailer``

   .. grid-item-card:: Детский раздел
      :link: yandex_music._client_async.children_landing
      :link-type: doc

      ``children_landing_catalogue``, ``children_landing_category``, ``children_landing_category_albums``, ``children_landing_compilation``, ``children_landing_editorial_albums``, ``children_landing_editorial_playlists``, ``kids_liked_albums``, ``kids_liked_playlists``, ``kids_liked_tracks``

   .. grid-item-card:: Видеоклипы
      :link: yandex_music._client_async.clips
      :link-type: doc

      ``clips``, ``clips_will_like``

   .. grid-item-card:: Концерты
      :link: yandex_music._client_async.concerts
      :link-type: doc

      ``artists_concerts``, ``concert_info``, ``concert_skeleton``, ``concerts_by_artists``, ``concerts_details``, ``concerts_feed``, ``concerts_locations``, ``concerts_tab_config``

   .. grid-item-card:: Авторы контента
      :link: yandex_music._client_async.credits
      :link-type: doc

      ``clips_credits``, ``tracks_credits``

   .. grid-item-card:: OAuth Device Flow
      :link: yandex_music._client_async.device_auth
      :link-type: doc

      ``device_auth``, ``poll_device_token``, ``request_device_code``

   .. grid-item-card:: Дисклеймеры
      :link: yandex_music._client_async.disclaimers
      :link-type: doc

      ``albums_disclaimer``, ``artists_disclaimer``, ``clips_disclaimer``, ``disclaimers``, ``tracks_disclaimer``

   .. grid-item-card:: Динамические страницы
      :link: yandex_music._client_async.dynamic_pages
      :link-type: doc

      ``dynamic_pages_main_page_communication``, ``dynamic_pages_promo_code_consume``, ``dynamic_pages_promo_code_status``, ``dynamic_pages_screen``, ``dynamic_pages_splash``, ``dynamic_pages_trigger``, ``dynamic_pages_trigger_action``, ``dynamic_pages_trigger_action_v2``, ``dynamic_pages_trigger_action_v3``, ``dynamic_pages_trigger_shown``, ``dynamic_pages_trigger_shown_v2``, ``dynamic_pages_trigger_shown_v3``, ``dynamic_pages_triggers``, ``dynamic_pages_triggers_v2``, ``dynamic_pages_triggers_v3``

   .. grid-item-card:: Информеры плеера
      :link: yandex_music._client_async.informers
      :link-type: doc

      ``player_informers``

   .. grid-item-card:: Лейблы
      :link: yandex_music._client_async.labels
      :link-type: doc

      ``label``, ``label_albums``, ``label_artists``

   .. grid-item-card:: Лендинг и фид
      :link: yandex_music._client_async.landing
      :link-type: doc

      ``chart``, ``feed``, ``feed_playlist_seen``, ``feed_promotion``, ``feed_wizard_artists``, ``feed_wizard_entry_block``, ``feed_wizard_finish``, ``feed_wizard_genres``, ``feed_wizard_is_passed``, ``genres``, ``infinite_feed``, ``landing``, ``landing_block_entities``, ``landing_promo_preview``, ``landing_skeleton``, ``landing_special_header``, ``landing_tag_block_entities``, ``new_playlists``, ``new_releases``, ``personal_top_artists``, ``podcasts``, ``skeleton_block``, ``tags``, ``top_by_genre``

   .. grid-item-card:: Коллекция
      :link: yandex_music._client_async.library
      :link-type: doc

      ``collection_sync``, ``library_all_ids``

   .. grid-item-card:: Лайки и дизлайки
      :link: yandex_music._client_async.likes
      :link-type: doc

      ``users_dislikes_artists``, ``users_dislikes_artists_add``, ``users_dislikes_artists_remove``, ``users_dislikes_clips_add``, ``users_dislikes_tracks``, ``users_dislikes_tracks_add``, ``users_dislikes_tracks_remove``, ``users_likes_albums``, ``users_likes_albums_add``, ``users_likes_albums_page``, ``users_likes_albums_remove``, ``users_likes_artists``, ``users_likes_artists_add``, ``users_likes_artists_page``, ``users_likes_artists_remove``, ``users_likes_clips``, ``users_likes_clips_add``, ``users_likes_clips_remove``, ``users_likes_playlists``, ``users_likes_playlists_add``, ``users_likes_playlists_remove``, ``users_likes_tracks``, ``users_likes_tracks_add``, ``users_likes_tracks_remove``

   .. grid-item-card:: Метатеги
      :link: yandex_music._client_async.metatags
      :link-type: doc

      ``metatag``, ``metatag_albums``, ``metatag_artists``, ``metatag_playlists``, ``metatags``

   .. grid-item-card:: История прослушивания
      :link: yandex_music._client_async.music_history
      :link-type: doc

      ``music_history``, ``music_history_items``

   .. grid-item-card:: Книги и подкасты
      :link: yandex_music._client_async.non_music
      :link-type: doc

      ``albums_chart``, ``non_music_book_about``, ``non_music_bookshelf``, ``non_music_catalogue``, ``non_music_category``, ``non_music_category_albums``, ``non_music_compilation``, ``non_music_continue_listen``, ``non_music_editorial_albums``, ``non_music_editorial_playlists``, ``non_music_episode_about``, ``non_music_liked``, ``non_music_new_episodes``, ``non_music_podcast_about``, ``non_music_recently_played``, ``podcasts_chart``, ``podcasts_chart_category``

   .. grid-item-card:: Закреплённые
      :link: yandex_music._client_async.pins
      :link-type: doc

      ``pin_album``, ``pin_artist``, ``pin_playlist``, ``pin_wave``, ``pins``, ``unpin_album``, ``unpin_artist``, ``unpin_playlist``, ``unpin_wave``

   .. grid-item-card:: Плейлисты
      :link: yandex_music._client_async.playlists
      :link-type: doc

      ``playlist``, ``playlist_similar_entities``, ``playlists``, ``playlists_collective_join``, ``playlists_list``, ``playlists_personal``, ``users_playlists``, ``users_playlists_change``, ``users_playlists_change_position``, ``users_playlists_cover_clear``, ``users_playlists_cover_upload``, ``users_playlists_create``, ``users_playlists_delete``, ``users_playlists_delete_track``, ``users_playlists_description``, ``users_playlists_insert_track``, ``users_playlists_kinds``, ``users_playlists_list``, ``users_playlists_name``, ``users_playlists_recommendations``, ``users_playlists_trailer``, ``users_playlists_visibility``, ``users_settings``

   .. grid-item-card:: Предсохранения
      :link: yandex_music._client_async.presaves
      :link-type: doc

      ``users_presaves``, ``users_presaves_add``, ``users_presaves_remove``

   .. grid-item-card:: Продвижение альбомов
      :link: yandex_music._client_async.promo
      :link-type: doc

      ``promo_album``, ``promo_block_banners``, ``promo_cards``, ``promo_feedback``

   .. grid-item-card:: Очередь
      :link: yandex_music._client_async.queue
      :link-type: doc

      ``queue``, ``queue_create``, ``queue_update_position``, ``queues_list``

   .. grid-item-card:: Радио
      :link: yandex_music._client_async.radio
      :link-type: doc

      ``rotor_account_status``, ``rotor_station_feedback``, ``rotor_station_feedback_radio_started``, ``rotor_station_feedback_skip``, ``rotor_station_feedback_track_finished``, ``rotor_station_feedback_track_started``, ``rotor_station_info``, ``rotor_station_settings2``, ``rotor_station_stream``, ``rotor_station_stream_feedback``, ``rotor_station_tracks``, ``rotor_stations_dashboard``, ``rotor_stations_list``

   .. grid-item-card:: Эфирное радио
      :link: yandex_music._client_async.radio_regions
      :link-type: doc

      ``radio_region``, ``radio_regions``, ``radio_user_region``

   .. grid-item-card:: Итоги прослушивания
      :link: yandex_music._client_async.recap
      :link-type: doc

      ``recap_artist``, ``recap_kids``, ``recap_podcast``, ``recap_special``, ``recap_user``

   .. grid-item-card:: Сессии радио
      :link: yandex_music._client_async.rotor_sessions
      :link-type: doc

      ``rotor_cache_recommendation``, ``rotor_combined_session_landing``, ``rotor_combined_session_new``, ``rotor_combined_session_next``, ``rotor_offline_recommender``, ``rotor_session_clone``, ``rotor_session_feedback``, ``rotor_session_feedback_radio_started``, ``rotor_session_feedback_skip``, ``rotor_session_feedback_track_finished``, ``rotor_session_feedback_track_started``, ``rotor_session_feedbacks``, ``rotor_session_info``, ``rotor_session_new``, ``rotor_session_tracks``, ``rotor_sessions_feedbacks``

   .. grid-item-card:: Поиск
      :link: yandex_music._client_async.search
      :link-type: doc

      ``search``, ``search_feedback``, ``search_instant_mixed``, ``search_q2v_suggestions_feedback``, ``search_suggest``, ``users_search_history``, ``users_search_history_clear``

   .. grid-item-card:: Поиск в плейлисте
      :link: yandex_music._client_async.search_playlist
      :link-type: doc

      ``playlist_search_tracks``

   .. grid-item-card:: Позиции прослушивания
      :link: yandex_music._client_async.streams_progress
      :link-type: doc

      ``streams_progress_mark_album_finished``, ``streams_progress_mark_album_unfinished``, ``streams_progress_mark_finished``, ``streams_progress_mark_unfinished``, ``streams_progress_save_current``, ``streams_progress_sync``

   .. grid-item-card:: Фильтры треков
      :link: yandex_music._client_async.track_filters
      :link-type: doc

      ``track_filter``, ``track_filters``

   .. grid-item-card:: Треки
      :link: yandex_music._client_async.tracks
      :link-type: doc

      ``after_track``, ``lyric_views``, ``play_audio``, ``plays``, ``track_supplement``, ``track_v2``, ``tracks``, ``tracks_availability``, ``tracks_availability_sync``, ``tracks_download_info``, ``tracks_file_info``, ``tracks_file_info_batch``, ``tracks_file_info_v2``, ``tracks_file_info_v2_batch``, ``tracks_full_info``, ``tracks_lyrics``, ``tracks_similar``, ``tracks_similar_entities``, ``tracks_trailer``, ``tracks_v2``

   .. grid-item-card:: Собственные треки
      :link: yandex_music._client_async.ugc
      :link-type: doc

      ``ugc_track_change``, ``ugc_upload_file``, ``ugc_upload_url``

   .. grid-item-card:: Волна
      :link: yandex_music._client_async.wave
      :link-type: doc

      ``collection_waves``, ``collection_waves_like``, ``collection_waves_unlike``, ``rotor_wave_last``, ``rotor_wave_last_reset``, ``rotor_wave_settings``, ``wave_animations``, ``wave_button_personal_collection``, ``wave_share``, ``wave_share_create``, ``waves_batch``

   .. grid-item-card:: Комнаты
      :link: yandex_music._client_async.wave_rooms
      :link-type: doc

      ``wave_room``, ``wave_room_create``, ``wave_room_enter``, ``wave_room_exit``, ``wave_room_rename``, ``wave_room_resolve``, ``wave_rooms``

   .. grid-item-card:: Колесо рекомендаций
      :link: yandex_music._client_async.wheel
      :link-type: doc

      ``wheel``, ``wheel_feedbacks``

   .. grid-item-card:: Выбор любимых исполнителей
      :link: yandex_music._client_async.wizard
      :link-type: doc

      ``wizard_close``, ``wizard_finish``, ``wizard_initial_artists``, ``wizard_like``, ``wizard_similar_artists``, ``wizard_similar_artists_by_tap``, ``wizard_status``, ``wizard_unlike``

   .. grid-item-card:: Карточки со словами
      :link: yandex_music._client_async.words
      :link-type: doc

      ``words_big_cards``, ``words_cards``, ``words_cards_feedback``

```

```{eval-rst}
.. toctree::
   :hidden:
   :maxdepth: 1

   yandex_music._client_async.account
   yandex_music._client_async.albums
   yandex_music._client_async.artists
   yandex_music._client_async.children_landing
   yandex_music._client_async.clips
   yandex_music._client_async.concerts
   yandex_music._client_async.credits
   yandex_music._client_async.device_auth
   yandex_music._client_async.disclaimers
   yandex_music._client_async.dynamic_pages
   yandex_music._client_async.informers
   yandex_music._client_async.labels
   yandex_music._client_async.landing
   yandex_music._client_async.library
   yandex_music._client_async.likes
   yandex_music._client_async.metatags
   yandex_music._client_async.music_history
   yandex_music._client_async.non_music
   yandex_music._client_async.pins
   yandex_music._client_async.playlists
   yandex_music._client_async.presaves
   yandex_music._client_async.promo
   yandex_music._client_async.queue
   yandex_music._client_async.radio
   yandex_music._client_async.radio_regions
   yandex_music._client_async.recap
   yandex_music._client_async.rotor_sessions
   yandex_music._client_async.search
   yandex_music._client_async.search_playlist
   yandex_music._client_async.streams_progress
   yandex_music._client_async.track_filters
   yandex_music._client_async.tracks
   yandex_music._client_async.ugc
   yandex_music._client_async.wave
   yandex_music._client_async.wave_rooms
   yandex_music._client_async.wheel
   yandex_music._client_async.wizard
   yandex_music._client_async.words
```
