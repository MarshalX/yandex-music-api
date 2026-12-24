from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Wave


@model
class RotorSessionInfo(YandexMusicModel):
    """Класс, представляющий сведения о существующей сессии радио.

    Note:
        Известные значения поля `session_type`: `track`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор сессии радио.
        session_type (:obj:`str`, optional): Тип сессии.
        original_seeds (:obj:`list` из :obj:`str`, optional): Сиды, с которыми создана сессия.
        accepted_seeds (:obj:`list` из :obj:`str`, optional): Принятые сиды.
        description_seed (:obj:`str`, optional): Сид, описывающий сессию.
        wave (:obj:`yandex_music.Wave`, optional): Волна сессии. Возвращается при `include_wave_model`.
        terminated (:obj:`bool`, optional): Завершена ли сессия.
        incognito (:obj:`bool`, optional): Не учитываются ли прослушивания в рекомендациях.
        child (:obj:`bool`, optional): Включён ли детский режим.
        allow_explicit (:obj:`bool`, optional): Разрешён ли контент с ненормативной лексикой.
        created_at (:obj:`str`, optional): Дата и время создания.
        last_access (:obj:`str`, optional): Дата и время последнего обращения.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    session_type: Optional[str] = None
    original_seeds: Optional[List[str]] = None
    accepted_seeds: Optional[List[str]] = None
    description_seed: Optional[str] = None
    wave: Optional['Wave'] = None
    terminated: Optional[bool] = None
    incognito: Optional[bool] = None
    child: Optional[bool] = None
    allow_explicit: Optional[bool] = None
    created_at: Optional[str] = None
    last_access: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
