from typing import Dict

from yandex_music import (
    Album,
    Artist,
    Client,
    Cover,
    JSONType,
    SkeletonViewAllAction,
    Wave,
    WaveAgent,
    WheelItemData,
    WheelResumeFrom,
)


class TestWheelItemData:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    color = '#a1b2c3'

    def test_expected_values(
        self,
        wheel_item_data: WheelItemData,
        album: Album,
        artist: Artist,
        cover: Cover,
        skeleton_view_all_action: SkeletonViewAllAction,
        wave: Wave,
        wave_agent: WaveAgent,
        wheel_resume_from: WheelResumeFrom,
    ) -> None:
        assert wheel_item_data.id == self.id
        assert wheel_item_data.title == self.title
        assert wheel_item_data.description == self.description
        assert wheel_item_data.wave == wave
        assert wheel_item_data.agent == wave_agent
        assert wheel_item_data.album == album
        assert wheel_item_data.artists == [artist]
        assert wheel_item_data.resume_from == wheel_resume_from
        assert wheel_item_data.action == skeleton_view_all_action
        assert wheel_item_data.cover == cover
        assert wheel_item_data.color == self.color

    def test_de_json_none(self, client: Client) -> None:
        assert WheelItemData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelItemData.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        album: Album,
        artist: Artist,
        cover: Cover,
        skeleton_view_all_action: SkeletonViewAllAction,
        wave: Wave,
        wave_agent: WaveAgent,
        wheel_resume_from: WheelResumeFrom,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'wave': wave.to_dict(),
            'agent': wave_agent.to_dict(),
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'resumeFrom': wheel_resume_from.to_dict(),
            'action': skeleton_view_all_action.to_dict(),
            'cover': cover.to_dict(),
            'color': self.color,
        }

        result = WheelItemData.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.description == self.description
        assert result.wave == wave
        assert result.agent == wave_agent
        assert result.album == album
        assert result.artists == [artist]
        assert result.resume_from == wheel_resume_from
        assert result.action == skeleton_view_all_action
        assert result.cover == cover
        assert result.color == self.color

    def test_equality(self, album: Album, wave: Wave) -> None:
        a = WheelItemData(id=self.id, title=self.title, album=album, wave=wave)
        b = WheelItemData(id=None, title=self.title, album=album, wave=wave)
        c = WheelItemData(id=self.id, title=self.title, album=album, wave=wave)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
