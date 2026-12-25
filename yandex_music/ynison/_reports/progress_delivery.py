from dataclasses import dataclass


@dataclass(frozen=True, eq=False)
class ProgressDelivery:
    """Класс, представляющий несохранённую позицию прослушивания.

    Attributes:
        track_id (:obj:`str`): Идентификатор трека.
        position_sec (:obj:`int`): Позиция в секундах.
        duration_sec (:obj:`int`): Длительность в секундах.
        timestamp (:obj:`str`): Дата и время позиции в формате ISO 8601.
    """

    track_id: str
    position_sec: int
    duration_sec: int
    timestamp: str

    @property
    def is_finished(self) -> bool:
        """Дослушан ли трек."""
        return self.position_sec >= self.duration_sec
