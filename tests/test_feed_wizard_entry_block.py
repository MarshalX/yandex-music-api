from typing import Dict

from yandex_music import Artist, Client, FeedWizardEntryBlock, JSONType


class TestFeedWizardEntryBlock:
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    need_to_pass_wizard = True

    def test_expected_values(self, feed_wizard_entry_block: FeedWizardEntryBlock, artist: Artist) -> None:
        assert feed_wizard_entry_block.title == self.title
        assert feed_wizard_entry_block.description == self.description
        assert feed_wizard_entry_block.artists == [artist]
        assert feed_wizard_entry_block.need_to_pass_wizard is self.need_to_pass_wizard

    def test_de_json_none(self, client: Client) -> None:
        assert FeedWizardEntryBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FeedWizardEntryBlock.de_list([], client) == []

    def test_de_json_all(self, client: Client, artist: Artist) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'description': self.description,
            'artists': [artist.to_dict()],
            'needToPassWizard': self.need_to_pass_wizard,
        }

        result = FeedWizardEntryBlock.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.description == self.description
        assert result.artists == [artist]
        assert result.need_to_pass_wizard is self.need_to_pass_wizard

    def test_equality(self, artist: Artist) -> None:
        a = FeedWizardEntryBlock(title=self.title, artists=[artist])
        b = FeedWizardEntryBlock(title=None, artists=[artist])
        c = FeedWizardEntryBlock(title=self.title, artists=[artist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
