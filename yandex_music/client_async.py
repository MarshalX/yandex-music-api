import logging
from typing import Optional

from yandex_music import Status, YandexMusicObject, __copyright__, __license__, __version__
from yandex_music._client_async.account import AccountMixin
from yandex_music._client_async.ads import AdsMixin
from yandex_music._client_async.albums import AlbumsMixin
from yandex_music._client_async.artists import ArtistsMixin
from yandex_music._client_async.children_landing import ChildrenLandingMixin
from yandex_music._client_async.clips import ClipsMixin
from yandex_music._client_async.concerts import ConcertsMixin
from yandex_music._client_async.credits import CreditsMixin
from yandex_music._client_async.device_auth import DeviceAuthMixin
from yandex_music._client_async.disclaimers import DisclaimersMixin
from yandex_music._client_async.dynamic_pages import DynamicPagesMixin
from yandex_music._client_async.informers import InformersMixin
from yandex_music._client_async.labels import LabelsMixin
from yandex_music._client_async.landing import LandingMixin
from yandex_music._client_async.library import LibraryMixin
from yandex_music._client_async.likes import LikesMixin
from yandex_music._client_async.metatags import MetatagsMixin
from yandex_music._client_async.music_history import MusicHistoryMixin
from yandex_music._client_async.non_music import NonMusicMixin
from yandex_music._client_async.pins import PinsMixin
from yandex_music._client_async.playlists import PlaylistsMixin
from yandex_music._client_async.presaves import PresavesMixin
from yandex_music._client_async.promo import PromoMixin
from yandex_music._client_async.queue import QueueMixin
from yandex_music._client_async.radio import RadioMixin
from yandex_music._client_async.radio_regions import RadioRegionsMixin
from yandex_music._client_async.recap import RecapMixin
from yandex_music._client_async.rotor_sessions import RotorSessionsMixin
from yandex_music._client_async.search import SearchMixin
from yandex_music._client_async.search_playlist import SearchPlaylistMixin
from yandex_music._client_async.streams_progress import StreamsProgressMixin
from yandex_music._client_async.track_filters import TrackFiltersMixin
from yandex_music._client_async.tracks import TracksMixin
from yandex_music._client_async.ugc import UgcMixin
from yandex_music._client_async.wave import WaveMixin
from yandex_music._client_async.wave_rooms import WaveRoomsMixin
from yandex_music._client_async.wheel import WheelMixin
from yandex_music._client_async.wizard import WizardMixin
from yandex_music._client_async.words import WordsMixin
from yandex_music.utils.json_backend import JsonBackend
from yandex_music.utils.request_async import Request
from yandex_music.utils.schema_mismatch import SchemaMismatchHandler

logging.getLogger(__name__).addHandler(logging.NullHandler())


class ClientAsync(
    AccountMixin,
    AlbumsMixin,
    ClipsMixin,
    ConcertsMixin,
    CreditsMixin,
    DeviceAuthMixin,
    DisclaimersMixin,
    DynamicPagesMixin,
    InformersMixin,
    LabelsMixin,
    LandingMixin,
    LibraryMixin,
    TracksMixin,
    SearchMixin,
    StreamsProgressMixin,
    SearchPlaylistMixin,
    PlaylistsMixin,
    UgcMixin,
    AdsMixin,
    RadioMixin,
    RadioRegionsMixin,
    RotorSessionsMixin,
    WaveMixin,
    WaveRoomsMixin,
    WizardMixin,
    ArtistsMixin,
    LikesMixin,
    MetatagsMixin,
    MusicHistoryMixin,
    PinsMixin,
    PresavesMixin,
    QueueMixin,
    NonMusicMixin,
    ChildrenLandingMixin,
    TrackFiltersMixin,
    WheelMixin,
    RecapMixin,
    PromoMixin,
    WordsMixin,
    YandexMusicObject,
):
    """Класс, представляющий клиент Yandex Music.

    Note:
        Доступные языки: en, uz, uk, us, ru, kk, hy.

        Поле `device` используется только при работе с очередью прослушивания.

    Attributes:
        logger (:obj:`logging.Logger`): Объект логгера.
        token (:obj:`str`): Уникальный ключ для аутентификации.
        base_url (:obj:`str`): Ссылка на API Yandex Music.
        me (:obj:`yandex_music.Status`): Информация об аккаунте.
        device (:obj:`str`): Строка, содержащая сведения об устройстве, с которого выполняются запросы.
        report_unknown_fields (:obj:`bool`): Включены ли предупреждения о неизвестных полях от API,
            которых нет в библиотеке.
        strict (:obj:`bool`): Вызывать ли исключение при отсутствии обязательных полей в ответе API.
        on_schema_mismatch (:obj:`Callable`, optional): Обработчик расхождений моделей с ответами API.

    Args:
        token (:obj:`str`, optional): Уникальный ключ для аутентификации.
        base_url (:obj:`str`, optional): Ссылка на API Yandex Music.
        request (:obj:`yandex_music.utils.request.Request`, optional): Пре-инициализация
            :class:`yandex_music.utils.request.Request`.
        language (:obj:`str`, optional): Язык, на котором будут приходить ответы от API. По умолчанию русский.
        report_unknown_fields (:obj:`bool`, optional): Включить предупреждения о неизвестных полях от API,
            которых нет в библиотеке.
        strict (:obj:`bool`, optional): Вызывать :class:`yandex_music.exceptions.SchemaMismatchError` при отсутствии
            обязательных полей в ответе API. По умолчанию такие поля заполняются ``None``, а в лог пишется отчёт.
        on_schema_mismatch (:obj:`Callable`, optional): Обработчик расхождений моделей с ответами API, принимающий
            :class:`yandex_music.utils.schema_mismatch.SchemaMismatch`. Заменяет предупреждение в лог.
            Вызывается один раз на модель и набор полей за процесс.
        json_backend (:obj:`yandex_music.utils.json_backend.JsonBackend`, optional): JSON библиотека.
            Если передан вместе с `request`, заменяет его JSON библиотеку. По умолчанию используется глобальная.
    """

    __notice_displayed = True  # больше не используется

    def __init__(
        self,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
        request: Optional[Request] = None,
        language: str = 'ru',
        report_unknown_fields: bool = False,
        json_backend: Optional[JsonBackend] = None,
        strict: bool = False,
        on_schema_mismatch: Optional[SchemaMismatchHandler] = None,
    ) -> None:
        if not ClientAsync.__notice_displayed:
            print(f'Yandex Music API v{__version__}, {__copyright__}')
            print(f'Licensed under the terms of the {__license__}', end='\n\n')
            ClientAsync.__notice_displayed = True

        self.logger = logging.getLogger(__name__)
        self.token = token

        if base_url is None:
            base_url = 'https://api.music.yandex.net'

        self.base_url = base_url

        self.report_unknown_fields = report_unknown_fields
        self.strict = strict
        self.on_schema_mismatch = on_schema_mismatch

        if request is not None:
            self._request = request
            _ = self._request.set_and_return_client(self)
        else:
            self._request = Request(self)

        if json_backend is not None:
            self._request.json_backend = json_backend

        self.language = language
        self._request.set_language(self.language)

        self.device = (
            'os=Python; os_version=; manufacturer=Marshal; model=Yandex Music API; clid=; device_id=random; uuid=random'
        )

        self.me: Optional[Status] = None
        self.account_uid: Optional[int] = None

    @property
    def request(self) -> Request:
        """:obj:`yandex_music.utils.request.Request`: Объект вспомогательного класса для отправки запросов."""
        return self._request
