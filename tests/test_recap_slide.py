from typing import Dict

from yandex_music import (
    Client,
    JSONType,
    RecapBackground,
    RecapButton,
    RecapContent,
    RecapMeta,
    RecapSlide,
    RecapState,
    TrailerInfo,
)


class TestRecapSlide:
    id = 'fake-id'
    promo_logo = 'https://example.com/promo_logo'
    stop_trailer_on_enter = True

    def test_expected_values(
        self,
        recap_slide: RecapSlide,
        recap_background: RecapBackground,
        recap_button: RecapButton,
        recap_content: RecapContent,
        recap_meta: RecapMeta,
        recap_state: RecapState,
        trailer_info: TrailerInfo,
    ) -> None:
        assert recap_slide.id == self.id
        assert recap_slide.background == recap_background
        assert recap_slide.promo_logo == self.promo_logo
        assert recap_slide.button == recap_button
        assert recap_slide.content == recap_content
        assert recap_slide.trailer == trailer_info
        assert recap_slide.stop_trailer_on_enter is self.stop_trailer_on_enter
        assert recap_slide.meta == recap_meta
        assert recap_slide.states == [recap_state]

    def test_de_json_none(self, client: Client) -> None:
        assert RecapSlide.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapSlide.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        recap_background: RecapBackground,
        recap_button: RecapButton,
        recap_content: RecapContent,
        recap_meta: RecapMeta,
        recap_state: RecapState,
        trailer_info: TrailerInfo,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'background': recap_background.to_dict(),
            'promoLogo': self.promo_logo,
            'button': recap_button.to_dict(),
            'content': recap_content.to_dict(),
            'trailer': trailer_info.to_dict(),
            'stopTrailerOnEnter': self.stop_trailer_on_enter,
            'meta': recap_meta.to_dict(),
            'states': [recap_state.to_dict()],
        }

        result = RecapSlide.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.background == recap_background
        assert result.promo_logo == self.promo_logo
        assert result.button == recap_button
        assert result.content == recap_content
        assert result.trailer == trailer_info
        assert result.stop_trailer_on_enter is self.stop_trailer_on_enter
        assert result.meta == recap_meta
        assert result.states == [recap_state]

    def test_equality(self, recap_content: RecapContent) -> None:
        a = RecapSlide(id=self.id, content=recap_content)
        b = RecapSlide(id=None, content=recap_content)
        c = RecapSlide(id=self.id, content=recap_content)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
