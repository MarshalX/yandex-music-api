from typing import Dict

from yandex_music import Client, JSONType, RecapBlock, RecapImage, RecapMargin, RecapSize, RecapTextStyle


class TestRecapBlock:
    type = 'TEXT'
    text = 'Тестовый текст'
    max_lines = 19
    value = 15
    scale_type = 'fake-scale-type'
    horizontal_alignment = 'fake-horizontal-alignment'

    def test_expected_values(
        self,
        recap_block: RecapBlock,
        recap_image: RecapImage,
        recap_margin: RecapMargin,
        recap_size: RecapSize,
        recap_text_style: RecapTextStyle,
    ) -> None:
        assert recap_block.type == self.type
        assert recap_block.text == self.text
        assert recap_block.max_lines == self.max_lines
        assert recap_block.text_style == recap_text_style
        assert recap_block.value == self.value
        assert recap_block.image == recap_image
        assert recap_block.images == [recap_image]
        assert recap_block.size == recap_size
        assert recap_block.scale_type == self.scale_type
        assert recap_block.horizontal_alignment == self.horizontal_alignment
        assert recap_block.margin == recap_margin

    def test_de_json_none(self, client: Client) -> None:
        assert RecapBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapBlock.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        recap_image: RecapImage,
        recap_margin: RecapMargin,
        recap_size: RecapSize,
        recap_text_style: RecapTextStyle,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'text': self.text,
            'maxLines': self.max_lines,
            'textStyle': recap_text_style.to_dict(),
            'value': self.value,
            'image': recap_image.to_dict(),
            'images': [recap_image.to_dict()],
            'size': recap_size.to_dict(),
            'scaleType': self.scale_type,
            'horizontalAlignment': self.horizontal_alignment,
            'margin': recap_margin.to_dict(),
        }

        result = RecapBlock.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.text == self.text
        assert result.max_lines == self.max_lines
        assert result.text_style == recap_text_style
        assert result.value == self.value
        assert result.image == recap_image
        assert result.images == [recap_image]
        assert result.size == recap_size
        assert result.scale_type == self.scale_type
        assert result.horizontal_alignment == self.horizontal_alignment
        assert result.margin == recap_margin

    def test_equality(self, recap_image: RecapImage) -> None:
        a = RecapBlock(type=self.type, text=self.text, value=self.value, image=recap_image)
        b = RecapBlock(type=None, text=self.text, value=self.value, image=recap_image)
        c = RecapBlock(type=self.type, text=self.text, value=self.value, image=recap_image)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
