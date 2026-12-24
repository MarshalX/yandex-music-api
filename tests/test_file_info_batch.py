from typing import Dict

from yandex_music import Client, FileDownloadInfo, FileInfoBatch, JSONType


class TestFileInfoBatch:
    def test_expected_values(self, file_info_batch: FileInfoBatch, file_download_info: FileDownloadInfo) -> None:
        assert file_info_batch.download_infos == [file_download_info]
        assert file_info_batch.file_infos == [file_download_info]

    def test_de_json_none(self, client: Client) -> None:
        assert FileInfoBatch.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FileInfoBatch.de_list([], client) == []

    def test_de_json_all(self, client: Client, file_download_info: FileDownloadInfo) -> None:
        json_dict: Dict[str, JSONType] = {
            'downloadInfos': [file_download_info.to_dict()],
            'fileInfos': [file_download_info.to_dict()],
        }

        result = FileInfoBatch.de_json(json_dict, client)

        assert result is not None
        assert result.download_infos == [file_download_info]
        assert result.file_infos == [file_download_info]

    def test_equality(self, file_download_info: FileDownloadInfo) -> None:
        a = FileInfoBatch(download_infos=[file_download_info], file_infos=[file_download_info])
        b = FileInfoBatch(download_infos=[], file_infos=[file_download_info])
        c = FileInfoBatch(download_infos=[file_download_info], file_infos=[file_download_info])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
