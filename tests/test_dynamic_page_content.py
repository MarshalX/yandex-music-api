from typing import Dict

from yandex_music import Client, DynamicPageButton, DynamicPageContent, JSONType


class TestDynamicPageContent:
    title = 'Тестовый заголовок'
    text = 'Тестовый текст'
    title_color = '#111111'
    text_color = '#222222'
    bg_url = 'https://example.com/bg'
    bg_url_large = 'https://example.com/bg_large'
    bg_color = '#333333'
    image_url = 'https://example.com/image'
    logo_url = 'https://example.com/logo'
    is_modal = 'true'
    with_shadow = 'false'
    close_action_id = 'close_1'
    disclaimer = 'Тестовый дисклеймер'
    disclaimer_color = '#444444'
    adv_disclaimer = 'Реклама'
    card: Dict[str, JSONType] = {'log_id': 'test_card'}
    templates: Dict[str, JSONType] = {'test_template': {'type': 'text'}}

    def test_expected_values(
        self, dynamic_page_content: DynamicPageContent, dynamic_page_button: DynamicPageButton
    ) -> None:
        assert dynamic_page_content.title == self.title
        assert dynamic_page_content.text == self.text
        assert dynamic_page_content.title_color == self.title_color
        assert dynamic_page_content.text_color == self.text_color
        assert dynamic_page_content.bg_url == self.bg_url
        assert dynamic_page_content.bg_url_large == self.bg_url_large
        assert dynamic_page_content.bg_color == self.bg_color
        assert dynamic_page_content.image_url == self.image_url
        assert dynamic_page_content.logo_url == self.logo_url
        assert dynamic_page_content.buttons == [dynamic_page_button]
        assert dynamic_page_content.is_modal == self.is_modal
        assert dynamic_page_content.with_shadow == self.with_shadow
        assert dynamic_page_content.close_action_id == self.close_action_id
        assert dynamic_page_content.disclaimer == self.disclaimer
        assert dynamic_page_content.disclaimer_color == self.disclaimer_color
        assert dynamic_page_content.adv_disclaimer == self.adv_disclaimer
        assert dynamic_page_content.card == self.card
        assert dynamic_page_content.templates == self.templates

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageContent.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageContent.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'title': self.title}

        result = DynamicPageContent.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title

    def test_de_json_all(self, client: Client, dynamic_page_button: DynamicPageButton) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'text': self.text,
            'titleColor': self.title_color,
            'textColor': self.text_color,
            'bgUrl': self.bg_url,
            'bgUrlLarge': self.bg_url_large,
            'bgColor': self.bg_color,
            'imageUrl': self.image_url,
            'logoUrl': self.logo_url,
            'buttons': [dynamic_page_button.to_dict()],
            'isModal': self.is_modal,
            'withShadow': self.with_shadow,
            'closeActionId': self.close_action_id,
            'disclaimer': self.disclaimer,
            'disclaimerColor': self.disclaimer_color,
            'advDisclaimer': self.adv_disclaimer,
            'card': self.card,
            'templates': self.templates,
        }

        result = DynamicPageContent.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.text == self.text
        assert result.title_color == self.title_color
        assert result.text_color == self.text_color
        assert result.bg_url == self.bg_url
        assert result.bg_url_large == self.bg_url_large
        assert result.bg_color == self.bg_color
        assert result.image_url == self.image_url
        assert result.logo_url == self.logo_url
        assert result.buttons == [dynamic_page_button]
        assert result.is_modal == self.is_modal
        assert result.with_shadow == self.with_shadow
        assert result.close_action_id == self.close_action_id
        assert result.disclaimer == self.disclaimer
        assert result.disclaimer_color == self.disclaimer_color
        assert result.adv_disclaimer == self.adv_disclaimer
        assert result.card == self.card
        assert result.templates == self.templates

    def test_equality(self) -> None:
        a = DynamicPageContent(title=self.title, text=self.text, bg_url=self.bg_url)
        b = DynamicPageContent(title='other', text=self.text, bg_url=self.bg_url)
        c = DynamicPageContent(title=self.title, text=self.text, bg_url=self.bg_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
