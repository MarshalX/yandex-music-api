from typing import TYPE_CHECKING, Optional, Union

from typing_extensions import override

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, JSONType, SessionPlayable


@model
class SessionEvent(YandexMusicModel):
    """Класс, представляющий событие обратной связи сессии радио.

    Note:
        Известные значения поля `type`: `radioStarted`, `trackStarted`, `trackFinished`, `skip`, `skipFailed`,
        `like`, `unlike`, `dislike`, `undislike`, `playableItemStarted`, `playableItemFinished`,
        `playableItemSkip`, `playableItemLike`, `playableItemUnlike`, `playableItemDislike`,
        `playableItemUndislike`, `combinedQueueStarted`, `ad`.

        Поле `timestamp` обязательно для всех событий. Событиям `trackStarted`, `trackFinished`, `skip`, `like`,
        `unlike`, `dislike`, `undislike` нужен `track_id`; событиям `playableItem*` нужен `playable`.
        Событиям `trackFinished`, `skip`, `dislike`, `playableItemFinished`, `playableItemSkip`,
        `playableItemDislike` нужен `total_played_seconds`.

        События лайков и дизлайков влияют только на рекомендации и не изменяют коллекцию пользователя.

    Attributes:
        type (:obj:`str`): Тип события.
        timestamp (:obj:`str` | :obj:`int` | :obj:`float`): Время события. Рекомендуется строка в формате
            ISO 8601 (например, `2024-01-01T12:00:00.000Z`).
        track_id (:obj:`str`, optional): Уникальный идентификатор трека (`id` или `id:album_id`).
        total_played_seconds (:obj:`int` | :obj:`float`, optional): Сколько секунд трека было проиграно.
        playable (:obj:`yandex_music.SessionPlayable`, optional): Проигрываемый объект.
        from_ (:obj:`str`, optional): Откуда начато воспроизведение. Передаётся с `radioStarted`.
        track_length_seconds (:obj:`int` | :obj:`float`, optional): Длительность трека в секундах. Передаётся с
            `trackFinished`.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: str
    timestamp: Union[str, int, float]
    track_id: Optional[str] = None
    total_played_seconds: Optional[Union[int, float]] = None
    playable: Optional['SessionPlayable'] = None
    from_: Optional[str] = None
    track_length_seconds: Optional[Union[int, float]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.timestamp, self.track_id, self.playable)

    @override
    def to_dict(self, for_request: bool = False) -> 'JSONType':
        """Рекурсивная сериализация объекта.

        Note:
            Незаполненные `from_` и `track_length_seconds` в запрос не попадают.

        Args:
            for_request (:obj:`bool`): Перевести ли обратно все поля в camelCase и игнорировать зарезервированные слова.

        Returns:
            :obj:`dict`: Сериализованный в dict объект.
        """
        data = super().to_dict(for_request)
        if not for_request or not isinstance(data, dict):
            return data

        optional_keys = ('from', 'trackLengthSeconds')

        return {key: value for key, value in data.items() if value is not None or key not in optional_keys}
