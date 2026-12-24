from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, FileDownloadInfo


@model
class FileInfoBatch(YandexMusicModel):
    """Класс, представляющий информацию о файлах нескольких треков.

    Note:
        Заполнен только список вызванного метода.

    Attributes:
        download_infos (:obj:`list` из :obj:`yandex_music.FileDownloadInfo`, optional): Информация для загрузки файлов
            из :meth:`yandex_music.Client.tracks_file_info_batch`.
        file_infos (:obj:`list` из :obj:`yandex_music.FileDownloadInfo`, optional): Информация для загрузки файлов из
            :meth:`yandex_music.Client.tracks_file_info_v2_batch`.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    download_infos: Optional[List['FileDownloadInfo']] = None
    file_infos: Optional[List['FileDownloadInfo']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.download_infos,
            self.file_infos,
        )
