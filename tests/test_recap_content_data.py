from typing import Dict

from yandex_music import (
    Client,
    JSONType,
    RecapBlock,
    RecapCollageImage,
    RecapContentData,
    RecapImage,
    RecapLayout,
    RecapStatsItem,
    RecapText,
)


class TestRecapContentData:
    vertical_alignment = 'fake-vertical-alignment'
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'
    overlay_image = 'fake-overlay-image'
    header = 'Тестовый текст'
    show_order = True

    def test_expected_values(
        self,
        recap_content_data: RecapContentData,
        recap_block: RecapBlock,
        recap_collage_image: RecapCollageImage,
        recap_image: RecapImage,
        recap_layout: RecapLayout,
        recap_stats_item: RecapStatsItem,
        recap_text: RecapText,
    ) -> None:
        assert recap_content_data.vertical_alignment == self.vertical_alignment
        assert recap_content_data.blocks == [recap_block]
        assert recap_content_data.title == self.title
        assert recap_content_data.subtitle == self.subtitle
        assert recap_content_data.image == recap_image
        assert recap_content_data.overlay_image == self.overlay_image
        assert recap_content_data.header == self.header
        assert recap_content_data.layout == recap_layout
        assert recap_content_data.show_order is self.show_order
        assert recap_content_data.items == [recap_stats_item]
        assert recap_content_data.texts == [recap_text]
        assert recap_content_data.images == [recap_collage_image]

    def test_de_json_none(self, client: Client) -> None:
        assert RecapContentData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapContentData.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        recap_block: RecapBlock,
        recap_collage_image: RecapCollageImage,
        recap_image: RecapImage,
        recap_layout: RecapLayout,
        recap_stats_item: RecapStatsItem,
        recap_text: RecapText,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'verticalAlignment': self.vertical_alignment,
            'blocks': [recap_block.to_dict()],
            'title': self.title,
            'subtitle': self.subtitle,
            'image': recap_image.to_dict(),
            'overlayImage': self.overlay_image,
            'header': self.header,
            'layout': recap_layout.to_dict(),
            'showOrder': self.show_order,
            'items': [recap_stats_item.to_dict()],
            'texts': [recap_text.to_dict()],
            'images': [recap_collage_image.to_dict()],
        }

        result = RecapContentData.de_json(json_dict, client)

        assert result is not None
        assert result.vertical_alignment == self.vertical_alignment
        assert result.blocks == [recap_block]
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.image == recap_image
        assert result.overlay_image == self.overlay_image
        assert result.header == self.header
        assert result.layout == recap_layout
        assert result.show_order is self.show_order
        assert result.items == [recap_stats_item]
        assert result.texts == [recap_text]
        assert result.images == [recap_collage_image]

    def test_equality(self, recap_block: RecapBlock) -> None:
        a = RecapContentData(title=self.title, subtitle=self.subtitle, header=self.header, blocks=[recap_block])
        b = RecapContentData(title=None, subtitle=self.subtitle, header=self.header, blocks=[recap_block])
        c = RecapContentData(title=self.title, subtitle=self.subtitle, header=self.header, blocks=[recap_block])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
