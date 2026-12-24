from typing import Dict, List

from yandex_music import Album, Artist, Client, FeedPromotion, FeedPromotionPlaylist, JSONType, Pager


class TestFeedPromotion:
    promo_id = 'fake-promo-id'
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'
    heading = 'Тестовый текст'
    category = 'fake-category'
    title_url = 'https://example.com/title_url'
    subtitle_url = 'https://example.com/subtitle_url'
    description = 'Тестовое описание'
    background = '#a1b2c3'
    image_position = 'fake-image-position'
    promotion_type = 'artists'
    start_date = '2020-01-01T00:00:00+00:00'
    tags: List[JSONType] = ['fake-tag']

    def test_expected_values(
        self,
        feed_promotion: FeedPromotion,
        album: Album,
        artist: Artist,
        feed_promotion_playlist: FeedPromotionPlaylist,
        pager: Pager,
    ) -> None:
        assert feed_promotion.promo_id == self.promo_id
        assert feed_promotion.title == self.title
        assert feed_promotion.subtitle == self.subtitle
        assert feed_promotion.heading == self.heading
        assert feed_promotion.category == self.category
        assert feed_promotion.title_url == self.title_url
        assert feed_promotion.subtitle_url == self.subtitle_url
        assert feed_promotion.description == self.description
        assert feed_promotion.background == self.background
        assert feed_promotion.image_position == self.image_position
        assert feed_promotion.promotion_type == self.promotion_type
        assert feed_promotion.start_date == self.start_date
        assert feed_promotion.tags == self.tags
        assert feed_promotion.pager == pager
        assert feed_promotion.artists == [artist]
        assert feed_promotion.albums == [album]
        assert feed_promotion.playlists == [feed_promotion_playlist]

    def test_de_json_none(self, client: Client) -> None:
        assert FeedPromotion.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FeedPromotion.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, album: Album, artist: Artist, feed_promotion_playlist: FeedPromotionPlaylist, pager: Pager
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'promoId': self.promo_id,
            'title': self.title,
            'subtitle': self.subtitle,
            'heading': self.heading,
            'category': self.category,
            'titleUrl': self.title_url,
            'subtitleUrl': self.subtitle_url,
            'description': self.description,
            'background': self.background,
            'imagePosition': self.image_position,
            'promotionType': self.promotion_type,
            'startDate': self.start_date,
            'tags': self.tags,
            'pager': pager.to_dict(),
            'artists': [artist.to_dict()],
            'albums': [album.to_dict()],
            'playlists': [feed_promotion_playlist.to_dict()],
        }

        result = FeedPromotion.de_json(json_dict, client)

        assert result is not None
        assert result.promo_id == self.promo_id
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.heading == self.heading
        assert result.category == self.category
        assert result.title_url == self.title_url
        assert result.subtitle_url == self.subtitle_url
        assert result.description == self.description
        assert result.background == self.background
        assert result.image_position == self.image_position
        assert result.promotion_type == self.promotion_type
        assert result.start_date == self.start_date
        assert result.tags == self.tags
        assert result.pager == pager
        assert result.artists == [artist]
        assert result.albums == [album]
        assert result.playlists == [feed_promotion_playlist]

    def test_equality(self) -> None:
        a = FeedPromotion(promo_id=self.promo_id, title=self.title)
        b = FeedPromotion(promo_id=None, title=self.title)
        c = FeedPromotion(promo_id=self.promo_id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
