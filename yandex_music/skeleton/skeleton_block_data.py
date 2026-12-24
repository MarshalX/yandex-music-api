from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover, SkeletonBlock, SkeletonShowCondition
    from yandex_music.skeleton.skeleton_source import SkeletonSource
    from yandex_music.skeleton.skeleton_tab import SkeletonTab
    from yandex_music.skeleton.skeleton_view_all_action import SkeletonViewAllAction


@model
class SkeletonBlockData(YandexMusicModel):
    """Класс, представляющий данные блока скелетона.

    Note:
        Для блока типа ``TABS`` заполняются поля ``tabs`` и ``selected_tab_index``.
        Для остальных блоков заполняются ``source``, ``title``, ``show_policy``, ``view_all_action``.

    Attributes:
        tabs (:obj:`list` из :obj:`yandex_music.SkeletonTab`, optional): Список вкладок.
        selected_tab_index (:obj:`int`, optional): Индекс выбранной вкладки.
        source (:obj:`yandex_music.SkeletonSource`, optional): Источник данных.
        title (:obj:`str`, optional): Заголовок блока.
        show_policy (:obj:`str`, optional): Политика отображения.
        view_all_action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие «Показать все».
        description (:obj:`str`, optional): Описание блока.
        cover_style (:obj:`str`, optional): Стиль обложек.
        anchor_id (:obj:`str`, optional): Уникальный идентификатор якоря.
        banner_id (:obj:`str`, optional): Уникальный идентификатор баннера.
        screen_id (:obj:`str`, optional): Уникальный идентификатор экрана.
        size (:obj:`str`, optional): Размер блока.
        show_condition (:obj:`yandex_music.SkeletonShowCondition`, optional): Условие показа блока.
        blocks (:obj:`list` из :obj:`yandex_music.SkeletonBlock`, optional): Вложенные блоки.
        playlist_type (:obj:`str`, optional): Тип плейлиста.
        cover (:obj:`yandex_music.Cover`, optional): Обложка блока.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    tabs: Optional[List['SkeletonTab']] = None
    selected_tab_index: Optional[int] = None
    source: Optional['SkeletonSource'] = None
    title: Optional[str] = None
    show_policy: Optional[str] = None
    view_all_action: Optional['SkeletonViewAllAction'] = None
    description: Optional[str] = None
    cover_style: Optional[str] = None
    anchor_id: Optional[str] = None
    banner_id: Optional[str] = None
    screen_id: Optional[str] = None
    size: Optional[str] = None
    show_condition: Optional['SkeletonShowCondition'] = None
    blocks: Optional[List['SkeletonBlock']] = None
    playlist_type: Optional[str] = None
    cover: Optional['Cover'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.tabs, self.source, self.title)
