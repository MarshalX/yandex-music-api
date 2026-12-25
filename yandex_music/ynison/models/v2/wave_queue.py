"""Модель WaveQueue."""

from dataclasses import dataclass, field
from typing import List, Optional

from yandex_music.ynison.models.v2._codec import UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.track_playable import TrackPlayable
from yandex_music.ynison.models.v2.track_source_with_key import TrackSourceWithKey
from yandex_music.ynison.models.v2.wave_session import WaveSession


@dataclass
class WaveQueue(YnisonV2Message):
    """Волновая/универсальная очередь из ``TrackPlayable``.

    Поддерживает смешивание треков из разных фонотечных источников, ручное изменение очереди и рекомендательное
    продолжение. После появления ``WaveSession`` очередь может автоматически продлеваться рекомендациями из этой
    rotor-сессии.

    Может находиться в двух состояниях:

    1. Играли только треки фонотечных сущностей (исполнитель, плейлист, альбом), но еще не были запрошены
       рекомендательные треки.
    2. Рекомендательные треки были запрошены.

    В состоянии "без рекомендательных треков" очередь не имеет единого строкового идентификатора, т.к. состоит из треков
    разных сущностей. Для различения таких очередей друг от друга следует использовать ``playable_list`` и
    ``track_sources``. Как ранее было в VARIOUS. В состоянии "без рекомендательных треков" значение поля ``wave_entity``
    не задано.

    В состоянии "с рекомендательными треками" у очереди в таблице сущностей, в дополнение к фонотечным записям
    ``track_sources``, появляется единственная и уникальная для всей очереди запись ``WaveSession``, которую можно
    использовать в качестве идентификатора. В этом состоянии поле ``wave_entity`` заполнено.

    Очередь состоит из трёх частей:

    1. Прослушанные и текущий треки - в ``playable_list``.
    2. Добавленные в очередь, но ещё не прослушанные треки - в ``playable_list``.
    3. Непрослушанный рекомендованный трек - в ``WaveSession.next_recommended_playable``.

    Непрослушанный рекомендованный трек находится только в ``WaveSession.next_recommended_playable`` и не дублируется в
    ``playable_list``. Перед началом воспроизведения он переносится в ``playable_list``.

    Attributes:
        current_playable_index (:obj:`int`):
            Индекс текущего трека в ``playable_list``. Всегда относится к исходному, нешафленному порядку
            ``playable_list``.

            Для ``WaveQueue`` список ``playable_list`` непустой, а индекс находится в его границах.
        live_playable_index (:obj:`int`):
            Индекс последнего достигнутого трека при наличии ``wave_entity``. Определяет границу между уже достигнутой
            частью очереди и добавленными, но ещё не прослушанными треками в ``playable_list``.

            Добавление трека после этой границы не изменяет индекс. Если трек вставлен перед элементом, на который
            указывает индекс, индекс сдвигается так, чтобы продолжить указывать на тот же достигнутый трек.

            Примеры при наличии ``wave_entity``:

            1. Есть очередь из треков ["0", "1", "2"], все прослушаны. Текущий трек "2". ``live_playable_index`` равен
               2.
            2. Есть очередь из треков ["0", "1", "2"], все прослушаны. Текущий трек "2". Ставим "играть следующим" трек
               "3a". Очередь теперь ["0", "1", "2", "3a"]. ``live_playable_index`` останется равен 2, т.к. трек "3a" ещё
               не прослушан.
            3. Есть очередь из треков ["0", "1", "2"], все прослушаны. Текущий трек "1". Ставим "играть следующим" трек
               "3a". Очередь теперь ["0", "1", "3a", "2"]. ``live_playable_index`` будет равен 3, т.к. последний
               прослушанный трек "2" сдвинулся.

            Валидным индексом считается:

            1. При наличии ``wave_entity`` - current_playable_index <= live_playable_index < playable_list.size.
            2. При отсутствии ``wave_entity`` - live_playable_index == playable_list.size.

            Поле обязательно к заполнению. Значение 0 трактуется буквально и допустимо только тогда, когда удовлетворяет
            перечисленным выше инвариантам.
        playable_list (:obj:`list` из :obj:`yandex_music.ynison.models.v2.TrackPlayable`):
            Треки в исходном, нешафленном порядке. Список может содержать один и тот же трек несколько раз; конкретное
            вхождение определяется индексом.

            Непрослушанный рекомендованный трек в этот список не входит. Трек из
            ``WaveSession.next_recommended_playable`` здесь не дублируется. Перед началом воспроизведения
            рекомендованный трек переносится в этот список.
        wave_entity (:obj:`yandex_music.ynison.models.v2.WaveSession`, optional):
            Rotor-сессия рекомендательного продолжения.

            Если поле заполнено, все рекомендации очереди относятся к одной этой сессии. Смешивать рекомендации из
            нескольких rotor-сессий в одной очереди нельзя. После появления сессии очередь продлевается только из неё;
            без сессии рекомендательное продолжение невозможно.
        track_sources (:obj:`list` из :obj:`yandex_music.ynison.models.v2.TrackSourceWithKey`):
            Таблица источников треков, уменьшающая объём состояния. ``TrackPlayable.track_source_key`` ссылается на ключ
            этой таблицы.

            Ключи не обязаны быть стабильными между snapshot-ами и могут генерироваться заново. В пределах одного
            snapshot ключи должны быть уникальными, а ссылки из playable - согласованными с таблицей.
    """

    current_playable_index: int = field(default=0, metadata=wire(UINT32))
    live_playable_index: int = field(default=0, metadata=wire(UINT32))
    playable_list: List[TrackPlayable] = field(
        default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(TrackPlayable)))
    )
    wave_entity: Optional[WaveSession] = field(default=None, metadata=wire(MessageCodec(WaveSession)))
    track_sources: List[TrackSourceWithKey] = field(
        default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(TrackSourceWithKey)))
    )
