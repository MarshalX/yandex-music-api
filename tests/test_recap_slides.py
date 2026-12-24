from typing import Dict

from yandex_music import Client, JSONType, RecapLogos, RecapSlide, RecapSlides


class TestRecapSlides:
    logo = 'https://example.com/logo'
    is_stories = True

    def test_expected_values(self, recap_slides: RecapSlides, recap_logos: RecapLogos, recap_slide: RecapSlide) -> None:
        assert recap_slides.logo == self.logo
        assert recap_slides.logos == recap_logos
        assert recap_slides.is_stories is self.is_stories
        assert recap_slides.slides == [recap_slide]

    def test_de_json_none(self, client: Client) -> None:
        assert RecapSlides.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapSlides.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_logos: RecapLogos, recap_slide: RecapSlide) -> None:
        json_dict: Dict[str, JSONType] = {
            'logo': self.logo,
            'logos': recap_logos.to_dict(),
            'isStories': self.is_stories,
            'slides': [recap_slide.to_dict()],
        }

        result = RecapSlides.de_json(json_dict, client)

        assert result is not None
        assert result.logo == self.logo
        assert result.logos == recap_logos
        assert result.is_stories is self.is_stories
        assert result.slides == [recap_slide]

    def test_equality(self, recap_slide: RecapSlide) -> None:
        a = RecapSlides(logo=self.logo, slides=[recap_slide])
        b = RecapSlides(logo=None, slides=[recap_slide])
        c = RecapSlides(logo=self.logo, slides=[recap_slide])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
