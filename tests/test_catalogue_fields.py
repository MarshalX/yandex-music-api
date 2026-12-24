from typing import Dict

import pytest

from yandex_music import (
    Album,
    Client,
    ContentRestrictions,
    JSONType,
    Playlist,
    PlaylistPersonalData,
    RotorSettings,
    SkeletonBlock,
    SkeletonBlockData,
    SkeletonShowCondition,
    Station,
    StationResult,
    WaveAgent,
)


class TestCatalogueFields:
    block_entity_data_id = 'fake-data-id'
    duration_left = 100
    album_type = 'audiobook'

    def test_album(self, client: Client, album: Album, content_restrictions: ContentRestrictions) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': album.id,
            'albumType': self.album_type,
            'contentRestrictions': content_restrictions.to_dict(),
            'durationLeft': self.duration_left,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = Album.de_json(json_dict, client)

        assert result is not None
        assert result.album_type == self.album_type
        assert result.content_restrictions == content_restrictions
        assert result.duration_left == self.duration_left
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_playlist(self, client: Client, playlist: Playlist, playlist_personal_data: PlaylistPersonalData) -> None:
        data = playlist.to_dict()
        assert isinstance(data, dict)
        json_dict: Dict[str, JSONType] = {
            **data,
            'personalData': playlist_personal_data.to_dict(),
            'durationLeft': self.duration_left,
            'blockEntityDataId': self.block_entity_data_id,
        }
        for field in ('personal_data', 'duration_left', 'block_entity_data_id'):
            _ = json_dict.pop(field)

        result = Playlist.de_json(json_dict, client)

        assert result is not None
        assert result == playlist
        assert result.personal_data == playlist_personal_data
        assert result.duration_left == self.duration_left
        assert result.block_entity_data_id == self.block_entity_data_id

    @pytest.mark.filterwarnings('error')
    def test_station_result(
        self, client: Client, station: Station, rotor_settings: RotorSettings, wave_agent: WaveAgent
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'station': station.to_dict(),
            'settings2': rotor_settings.to_dict(),
            'agent': wave_agent.to_dict(),
        }

        result = StationResult.de_json(json_dict, client)

        assert result is not None
        assert result.station == station
        assert result.settings is None
        assert result.settings2 == rotor_settings
        assert result.ad_params is None
        assert result.agent == wave_agent

    def test_skeleton_block_data(
        self, client: Client, skeleton_block: SkeletonBlock, skeleton_show_condition: SkeletonShowCondition
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'description': 'Тестовое описание',
            'coverStyle': 'fake-style',
            'anchorId': 'fake-anchor-id',
            'bannerId': 'fake-banner-id',
            'screenId': 'fake-screen-id',
            'size': 'fake-size',
            'showCondition': skeleton_show_condition.to_dict(),
            'blocks': [skeleton_block.to_dict()],
        }

        result = SkeletonBlockData.de_json(json_dict, client)

        assert result is not None
        assert result.description == 'Тестовое описание'
        assert result.cover_style == 'fake-style'
        assert result.anchor_id == 'fake-anchor-id'
        assert result.banner_id == 'fake-banner-id'
        assert result.screen_id == 'fake-screen-id'
        assert result.size == 'fake-size'
        assert result.show_condition == skeleton_show_condition
        assert result.blocks == [skeleton_block]
