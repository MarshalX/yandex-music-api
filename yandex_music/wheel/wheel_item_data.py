from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, Artist, ClientType, Cover, SkeletonViewAllAction, Wave, WaveAgent, WheelResumeFrom


@model
class WheelItemData(YandexMusicModel):
    """Класс, представляющий данные элемента колеса.

    Note:
        Набор заполненных полей зависит от типа элемента.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор промо.
        title (:obj:`str`, optional): Заголовок.
        description (:obj:`str`, optional): Описание.
        wave (:obj:`yandex_music.Wave`, optional): Волна.
        agent (:obj:`yandex_music.WaveAgent`, optional): Агент волны.
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители альбома.
        resume_from (:obj:`yandex_music.WheelResumeFrom`, optional): Место продолжения прослушивания.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        color (:obj:`str`, optional): Цвет.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    wave: Optional['Wave'] = None
    agent: Optional['WaveAgent'] = None
    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    resume_from: Optional['WheelResumeFrom'] = None
    action: Optional['SkeletonViewAllAction'] = None
    cover: Optional['Cover'] = None
    color: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.title, self.album, self.wave)
