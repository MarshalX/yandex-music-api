from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        ClientType,
        RecapAnimation,
        RecapBackground,
        RecapBackwardEntry,
        RecapUserActions,
        RecapVideo,
    )


@model
class RecapState(YandexMusicModel):
    """Класс, представляющий состояние слайда итогов.

    Note:
        Известные значения поля `type`: `APPEARANCE`, `EXIT`.

        Известные значения поля `advance`: `AUTO`, `TAP`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор состояния.
        type (:obj:`str`, optional): Тип состояния.
        advance (:obj:`str`, optional): Способ перехода к следующему состоянию.
        progress_percent (:obj:`float`, optional): Прогресс в процентах.
        button_hidden (:obj:`bool`, optional): Скрыта ли кнопка.
        animation (:obj:`yandex_music.RecapAnimation`, optional): Анимация.
        video (:obj:`yandex_music.RecapVideo`, optional): Управление видео.
        background (:obj:`yandex_music.RecapBackground`, optional): Фон.
        backward_entry (:obj:`yandex_music.RecapBackwardEntry`, optional): Возврат к состоянию.
        user_actions_during_transition (:obj:`yandex_music.RecapUserActions`, optional): Действия при нажатиях во время
            перехода.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    advance: Optional[str] = None
    progress_percent: Optional[float] = None
    button_hidden: Optional[bool] = None
    animation: Optional['RecapAnimation'] = None
    video: Optional['RecapVideo'] = None
    background: Optional['RecapBackground'] = None
    backward_entry: Optional['RecapBackwardEntry'] = None
    user_actions_during_transition: Optional['RecapUserActions'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type)
