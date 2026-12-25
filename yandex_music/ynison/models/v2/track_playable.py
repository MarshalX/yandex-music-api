"""Модель TrackPlayable."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, UINT32, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.track import Track


@dataclass
class TrackPlayable(YnisonV2Message):
    """Трек.

    Attributes:
        track (:obj:`yandex_music.ynison.models.v2.Track`, optional): Трек.
        batch_id (:obj:`str`, optional):
            Batch ID трека в рекомендациях. Каждый полученный из рекомендаций трек относится к определённому batch ID.
            Значение сохраняется и после начала воспроизведения, чтобы можно было отправлять rotor-feedback.

            Для трека, вручную добавленного в волновую очередь, batch ID генерируется активным клиентом и переносится
            вместе с треком. Для треков вне волновой очереди поле может отсутствовать. При добавлении треков через
            ``AddTracksToQueueCommand``, активное устройство генерирует один непустой batch ID на команду и назначает
            его всем добавленным вхождениям.
        track_source_key (:obj:`int`):
            Ключ источника из ``WaveQueue.track_sources``. Должен разрешаться в источник в пределах того же snapshot.
    """

    track: Optional[Track] = field(default=None, metadata=wire(MessageCodec(Track)))
    batch_id: Optional[str] = field(default=None, metadata=wire(STRING))
    track_source_key: int = field(default=0, metadata=wire(UINT32))
