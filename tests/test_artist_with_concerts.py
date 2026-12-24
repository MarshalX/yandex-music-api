from typing import Dict

from yandex_music import ArtistWithConcerts, Client, ConcertFeedItemData, JSONType


class TestArtistWithConcerts:
    artist_id = 12345

    def test_expected_values(
        self, artist_with_concerts: ArtistWithConcerts, concert_feed_item_data: ConcertFeedItemData
    ) -> None:
        assert artist_with_concerts.artist_id == self.artist_id
        assert artist_with_concerts.concerts == [concert_feed_item_data]

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistWithConcerts.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistWithConcerts.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'artistId': self.artist_id}

        result = ArtistWithConcerts.de_json(json_dict, client)

        assert result is not None
        assert result.artist_id == self.artist_id

    def test_de_json_all(self, client: Client, concert_feed_item_data: ConcertFeedItemData) -> None:
        json_dict: Dict[str, JSONType] = {
            'artistId': self.artist_id,
            'concerts': [concert_feed_item_data.to_dict()],
        }

        result = ArtistWithConcerts.de_json(json_dict, client)

        assert result is not None
        assert result.artist_id == self.artist_id
        assert result.concerts == [concert_feed_item_data]

    def test_equality(self, concert_feed_item_data: ConcertFeedItemData) -> None:
        a = ArtistWithConcerts(artist_id=self.artist_id, concerts=[concert_feed_item_data])
        b = ArtistWithConcerts(artist_id=999, concerts=[concert_feed_item_data])
        c = ArtistWithConcerts(artist_id=self.artist_id, concerts=[concert_feed_item_data])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
