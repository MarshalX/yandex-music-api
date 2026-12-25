"""Модель PerformPlaybackRequestCommand."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import first_set, wire
from yandex_music.ynison.models.v2.analytics_context import AnalyticsContext
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.play_album_request import PlayAlbumRequest
from yandex_music.ynison.models.v2.play_artist_request import PlayArtistRequest
from yandex_music.ynison.models.v2.play_fm_radio_request import PlayFmRadioRequest
from yandex_music.ynison.models.v2.play_generative_request import PlayGenerativeRequest
from yandex_music.ynison.models.v2.play_playlist_request import PlayPlaylistRequest
from yandex_music.ynison.models.v2.play_video_clips_request import PlayVideoClipsRequest
from yandex_music.ynison.models.v2.play_wave_request import PlayWaveRequest


@dataclass
class PerformPlaybackRequestCommand(YnisonV2Message):
    """Запуск нового воспроизведения.

    Пассивный клиент отправляет запрос на воспроизведение. Активное устройство получает треки и начинает
    воспроизведение.

    Attributes:
        play_album (:obj:`yandex_music.ynison.models.v2.PlayAlbumRequest`, optional):
            Запуск альбома. Входит в oneof ``request``.
        play_playlist (:obj:`yandex_music.ynison.models.v2.PlayPlaylistRequest`, optional):
            Запуск плейлиста. Входит в oneof ``request``.
        play_artist (:obj:`yandex_music.ynison.models.v2.PlayArtistRequest`, optional):
            Запуск треков исполнителя. Входит в oneof ``request``.
        play_wave (:obj:`yandex_music.ynison.models.v2.PlayWaveRequest`, optional):
            Запуск волны. Входит в oneof ``request``.
        play_generative (:obj:`yandex_music.ynison.models.v2.PlayGenerativeRequest`, optional):
            Запуск генеративного стрима. Входит в oneof ``request``.
        play_video_clips (:obj:`yandex_music.ynison.models.v2.PlayVideoClipsRequest`, optional):
            Запуск очереди видеоклипов. Входит в oneof ``request``.
        play_fm_radio (:obj:`yandex_music.ynison.models.v2.PlayFmRadioRequest`, optional):
            Запуск FM-радио. Входит в oneof ``request``.
        analytics_context (:obj:`yandex_music.ynison.models.v2.AnalyticsContext`, optional):
            Аналитический контекст воспроизведения.
    """

    play_album: Optional[PlayAlbumRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayAlbumRequest), oneof='request')
    )
    play_playlist: Optional[PlayPlaylistRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayPlaylistRequest), oneof='request')
    )
    play_artist: Optional[PlayArtistRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayArtistRequest), oneof='request')
    )
    play_wave: Optional[PlayWaveRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayWaveRequest), oneof='request')
    )
    play_generative: Optional[PlayGenerativeRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayGenerativeRequest), oneof='request')
    )
    play_video_clips: Optional[PlayVideoClipsRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayVideoClipsRequest), oneof='request')
    )
    play_fm_radio: Optional[PlayFmRadioRequest] = field(
        default=None, metadata=wire(MessageCodec(PlayFmRadioRequest), oneof='request')
    )
    analytics_context: Optional[AnalyticsContext] = field(default=None, metadata=wire(MessageCodec(AnalyticsContext)))

    @property
    def request(
        self,
    ) -> Optional[
        Union[
            PlayAlbumRequest,
            PlayPlaylistRequest,
            PlayArtistRequest,
            PlayWaveRequest,
            PlayGenerativeRequest,
            PlayVideoClipsRequest,
            PlayFmRadioRequest,
        ]
    ]:
        """Заполненное поле из oneof ``request``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(
            self.play_album,
            self.play_playlist,
            self.play_artist,
            self.play_wave,
            self.play_generative,
            self.play_video_clips,
            self.play_fm_radio,
        )
