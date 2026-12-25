from dataclasses import dataclass

from yandex_music import Play


@dataclass(frozen=True, eq=False)
class PlayDelivery:
    """Класс, представляющий неотправленное событие прослушивания.

    Attributes:
        play (:obj:`yandex_music.Play`): Событие.
    """

    play: Play
