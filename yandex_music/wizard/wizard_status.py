from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WizardStatus(YandexMusicModel):
    """Класс, представляющий необходимость пройти выбор любимых исполнителей.

    Attributes:
        need_to_pass_wizard (:obj:`bool`, optional): Нужно ли пройти выбор.
        need_to_pass_on_relogin (:obj:`bool`, optional): Нужно ли предложить выбор после повторного входа.
        need_to_pass_on_tabs (:obj:`bool`, optional): Нужно ли предложить выбор на вкладках.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    need_to_pass_wizard: Optional[bool] = None
    need_to_pass_on_relogin: Optional[bool] = None
    need_to_pass_on_tabs: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.need_to_pass_wizard, self.need_to_pass_on_relogin, self.need_to_pass_on_tabs)
