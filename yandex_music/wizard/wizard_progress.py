from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WizardProgress(YandexMusicModel):
    """Класс, представляющий прогресс выбора исполнителей.

    Note:
        Известные значения поля `type`: `COUNTER`, `ARTISTS`.

    Attributes:
        text (:obj:`str`, optional): Текст подсказки.
        type (:obj:`str`, optional): Тип.
        min_artists_for_passed_wizard (:obj:`int`, optional): Сколько исполнителей нужно выбрать.
        count_of_liked_artists (:obj:`int`, optional): Сколько исполнителей выбрано.
        upper_bound_of_likes (:obj:`int`, optional): Верхняя граница числа отметок.
        pass_bound_of_likes (:obj:`int`, optional): Число отметок для завершения выбора.
        wizard_finished (:obj:`bool`, optional): Завершён ли выбор исполнителей.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    text: Optional[str] = None
    type: Optional[str] = None
    min_artists_for_passed_wizard: Optional[int] = None
    count_of_liked_artists: Optional[int] = None
    upper_bound_of_likes: Optional[int] = None
    pass_bound_of_likes: Optional[int] = None
    wizard_finished: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.count_of_liked_artists, self.min_artists_for_passed_wizard)
