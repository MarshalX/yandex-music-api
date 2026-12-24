from typing import Dict

from yandex_music import Client, JSONType, NewEpisodesBlock, NewEpisodesEntity


class TestNewEpisodesBlock:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    type = 'fake-type'
    type_for_from = 'fake-type-for-from'

    def test_expected_values(
        self, new_episodes_block: NewEpisodesBlock, new_episodes_entity: NewEpisodesEntity
    ) -> None:
        assert new_episodes_block.id == self.id
        assert new_episodes_block.title == self.title
        assert new_episodes_block.type == self.type
        assert new_episodes_block.type_for_from == self.type_for_from
        assert new_episodes_block.entities == [new_episodes_entity]

    def test_de_json_none(self, client: Client) -> None:
        assert NewEpisodesBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NewEpisodesBlock.de_list([], client) == []

    def test_de_json_all(self, client: Client, new_episodes_entity: NewEpisodesEntity) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'type': self.type,
            'typeForFrom': self.type_for_from,
            'entities': [new_episodes_entity.to_dict()],
        }

        result = NewEpisodesBlock.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.type == self.type
        assert result.type_for_from == self.type_for_from
        assert result.entities == [new_episodes_entity]

    def test_equality(self) -> None:
        a = NewEpisodesBlock(id=self.id, type=self.type, title=self.title)
        b = NewEpisodesBlock(id=None, type=self.type, title=self.title)
        c = NewEpisodesBlock(id=self.id, type=self.type, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
