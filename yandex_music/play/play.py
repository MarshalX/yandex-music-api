from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class Play(YandexMusicModel):
    """Класс, представляющий событие прослушивания.

    Note:
        Объект отправляется в :meth:`yandex_music.Client.plays`. Незаполненные поля в запрос не попадают.

        Известные значения поля `change_reason`: `finish`, `skip`, `dislike`, `back_skip`, `other_track`, `in_progress`.

        Отправляйте событие с нулевыми позициями в начале прослушивания, промежуточное событие примерно через
        30 секунд и событие с итогом в конце. Поле `play_id` у них одинаковое.

    Attributes:
        from_ (:obj:`str`): Место в приложении, откуда запущено воспроизведение.
        play_id (:obj:`str`): Уникальный идентификатор прослушивания, одинаковый для его начала и конца.
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        album_id (:obj:`str`, optional): Уникальный идентификатор альбома.
        playlist_id (:obj:`str`, optional): Уникальный идентификатор плейлиста вида `uid:kind`.
        timestamp (:obj:`str`, optional): Дата и время события в формате ISO 8601.
        start_timestamp (:obj:`str`, optional): Дата и время начала прослушивания в формате ISO 8601.
        total_played_seconds (:obj:`float`, optional): Сколько секунд прослушано.
        start_position_seconds (:obj:`float`, optional): Позиция начала прослушивания в секундах.
        end_position_seconds (:obj:`float`, optional): Позиция конца прослушивания в секундах.
        track_length_seconds (:obj:`float`, optional): Длительность трека в секундах.
        expected_track_length_seconds (:obj:`float`, optional): Ожидаемая длительность трека в секундах.
        add_tracks_to_player_time (:obj:`str`, optional): Метка добавления треков в плеер.
        change_reason (:obj:`str`, optional): Причина окончания прослушивания.
        context (:obj:`str`, optional): Тип источника воспроизведения.
        context_item (:obj:`str`, optional): Уникальный идентификатор источника воспроизведения.
        radio_session_id (:obj:`str`, optional): Уникальный идентификатор сессии радио.
        batch_id (:obj:`str`, optional): Уникальный идентификатор пачки треков радио.
        generative_stream_id (:obj:`str`, optional): Уникальный идентификатор генеративного потока.
        navigation_id (:obj:`str`, optional): Уникальный идентификатор перехода по приложению.
        playback_action_id (:obj:`str`, optional): Уникальный идентификатор действия, запустившего воспроизведение.
        event_id (:obj:`str`, optional): Уникальный идентификатор события фида.
        block_id (:obj:`str`, optional): Уникальный идентификатор блока лендинга.
        entity_id (:obj:`str`, optional): Уникальный идентификатор сущности блока.
        alice_session_id (:obj:`str`, optional): Уникальный идентификатор сессии Алисы.
        listen_activity (:obj:`str`, optional): Активность при прослушивании.
        audio_output_type (:obj:`str`, optional): Тип аудиовыхода.
        audio_output_name (:obj:`str`, optional): Название аудиовыхода.
        audio_auto (:obj:`str`, optional): Подключение к автомобилю.
        max_player_stage (:obj:`str`, optional): Наибольшая степень раскрытия плеера.
        fade_mode (:obj:`str`, optional): Режим плавного перехода между треками.
        min_track_volume (:obj:`float`, optional): Наименьшая громкость за время прослушивания.
        max_track_volume (:obj:`float`, optional): Наибольшая громкость за время прослушивания.
        meta (:obj:`str`, optional): Дополнительные данные.
        from_cache (:obj:`bool`, optional): Воспроизведён ли трек из кеша.
        seek (:obj:`bool`, optional): Событие перемотки.
        pause (:obj:`bool`, optional): Событие паузы.
        smart_preview (:obj:`bool`, optional): Воспроизведён ли умный отрывок.
        is_repeated (:obj:`bool`, optional): Повтор ли трека.
        is_restored (:obj:`bool`, optional): Восстановлено ли воспроизведение после перезапуска.
        is_live_playable_index (:obj:`bool`, optional): Воспроизводится ли последняя позиция живой очереди.
        is_from_pumpkin (:obj:`bool`, optional): Получен ли трек из запасной выдачи.
        is_from_autoflow (:obj:`bool`, optional): Получен ли трек из автоматического продолжения очереди.
        is_from_offline_wave (:obj:`bool`, optional): Получен ли трек из волны без сети.
        utm_campaign (:obj:`str`, optional): Метка рекламной кампании.
        utm_medium (:obj:`str`, optional): Метка типа трафика.
        utm_source (:obj:`str`, optional): Метка источника трафика.
        utm_term (:obj:`str`, optional): Метка ключевого слова.
        yclid (:obj:`str`, optional): Метка клика по рекламе.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    from_: str
    play_id: str
    track_id: Optional[str] = None
    album_id: Optional[str] = None
    playlist_id: Optional[str] = None
    timestamp: Optional[str] = None
    start_timestamp: Optional[str] = None
    total_played_seconds: Optional[float] = None
    start_position_seconds: Optional[float] = None
    end_position_seconds: Optional[float] = None
    track_length_seconds: Optional[float] = None
    expected_track_length_seconds: Optional[float] = None
    add_tracks_to_player_time: Optional[str] = None
    change_reason: Optional[str] = None
    context: Optional[str] = None
    context_item: Optional[str] = None
    radio_session_id: Optional[str] = None
    batch_id: Optional[str] = None
    generative_stream_id: Optional[str] = None
    navigation_id: Optional[str] = None
    playback_action_id: Optional[str] = None
    event_id: Optional[str] = None
    block_id: Optional[str] = None
    entity_id: Optional[str] = None
    alice_session_id: Optional[str] = None
    listen_activity: Optional[str] = None
    audio_output_type: Optional[str] = None
    audio_output_name: Optional[str] = None
    audio_auto: Optional[str] = None
    max_player_stage: Optional[str] = None
    fade_mode: Optional[str] = None
    min_track_volume: Optional[float] = None
    max_track_volume: Optional[float] = None
    meta: Optional[str] = None
    from_cache: Optional[bool] = None
    seek: Optional[bool] = None
    pause: Optional[bool] = None
    smart_preview: Optional[bool] = None
    is_repeated: Optional[bool] = None
    is_restored: Optional[bool] = None
    is_live_playable_index: Optional[bool] = None
    is_from_pumpkin: Optional[bool] = None
    is_from_autoflow: Optional[bool] = None
    is_from_offline_wave: Optional[bool] = None
    utm_campaign: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_source: Optional[str] = None
    utm_term: Optional[str] = None
    yclid: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.play_id, self.from_, self.track_id, self.timestamp, self.total_played_seconds)
