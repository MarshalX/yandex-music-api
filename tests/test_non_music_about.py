from typing import Dict

from yandex_music import Client, ContentRestrictions, Cover, JSONType, NonMusicAbout, NonMusicAboutArtist


class TestNonMusicAbout:
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    likes_count = 21
    content_warning = 'fake-content-warning'

    def test_expected_values(
        self,
        non_music_about: NonMusicAbout,
        content_restrictions: ContentRestrictions,
        cover: Cover,
        non_music_about_artist: NonMusicAboutArtist,
    ) -> None:
        assert non_music_about.title == self.title
        assert non_music_about.description == self.description
        assert non_music_about.cover == cover
        assert non_music_about.likes_count == self.likes_count
        assert non_music_about.content_warning == self.content_warning
        assert non_music_about.content_restrictions == content_restrictions
        assert non_music_about.artists == [non_music_about_artist]

    def test_de_json_none(self, client: Client) -> None:
        assert NonMusicAbout.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NonMusicAbout.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        content_restrictions: ContentRestrictions,
        cover: Cover,
        non_music_about_artist: NonMusicAboutArtist,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'description': self.description,
            'cover': cover.to_dict(),
            'likesCount': self.likes_count,
            'contentWarning': self.content_warning,
            'contentRestrictions': content_restrictions.to_dict(),
            'artists': [non_music_about_artist.to_dict()],
        }

        result = NonMusicAbout.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.description == self.description
        assert result.cover == cover
        assert result.likes_count == self.likes_count
        assert result.content_warning == self.content_warning
        assert result.content_restrictions == content_restrictions
        assert result.artists == [non_music_about_artist]

    def test_equality(self) -> None:
        a = NonMusicAbout(title=self.title, description=self.description)
        b = NonMusicAbout(title=None, description=self.description)
        c = NonMusicAbout(title=self.title, description=self.description)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
