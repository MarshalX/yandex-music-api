from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import AfterTrackAdParams, ClientType

AD = 'ad'
FINISHED_TRACK_SHARE = 0.5


@model
class Ad(YandexMusicModel):
    """Класс, представляющий решение о показе рекламы после трека.

    Note:
        Известные значения полей `after_play` и `after_skip`: `none`, `ad`, `jingle`.

    Attributes:
        after_play (:obj:`str`, optional): Что воспроизвести, если трек дослушан.
        after_skip (:obj:`str`, optional): Что воспроизвести, если трек пропущен.
        ads_params (:obj:`yandex_music.AfterTrackAdParams`, optional): Параметры для рекламного модуля.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    after_play: Optional[str] = None
    after_skip: Optional[str] = None
    ads_params: Optional['AfterTrackAdParams'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.after_play, self.after_skip, self.ads_params)

    def is_required(self, played_share: float) -> bool:
        """Нужно ли показать рекламу после трека.

        Note:
            Трек считается дослушанным, если воспроизведена хотя бы половина.

        Args:
            played_share (:obj:`float`): Прослушанная доля трека от `0.0` до `1.0`.

        Returns:
            :obj:`bool`: :obj:`True`, если перед следующим треком нужна реклама.
        """
        decision = self.after_play if played_share >= FINISHED_TRACK_SHARE else self.after_skip
        return decision == AD
