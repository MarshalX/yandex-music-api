from typing import Dict

from yandex_music import Client, FamilyInviteInfo, JSONType


class TestFamilyInviteInfo:
    name = 'Тестовое имя'
    avatar_url = 'https://example.com/avatar'
    has_plus = True

    def test_expected_values(self, family_invite_info: FamilyInviteInfo) -> None:
        assert family_invite_info.name == self.name
        assert family_invite_info.avatar_url == self.avatar_url
        assert family_invite_info.has_plus is True

    def test_de_json_none(self, client: Client) -> None:
        assert FamilyInviteInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FamilyInviteInfo.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'name': self.name}

        result = FamilyInviteInfo.de_json(json_dict, client)

        assert result is not None
        assert result.name == self.name

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'name': self.name,
            'avatarUrl': self.avatar_url,
            'hasPlus': self.has_plus,
        }

        result = FamilyInviteInfo.de_json(json_dict, client)

        assert result is not None
        assert result.name == self.name
        assert result.avatar_url == self.avatar_url
        assert result.has_plus is True

    def test_equality(self) -> None:
        a = FamilyInviteInfo(name=self.name, avatar_url=self.avatar_url)
        b = FamilyInviteInfo(name='other', avatar_url=self.avatar_url)
        c = FamilyInviteInfo(name=self.name, avatar_url=self.avatar_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
