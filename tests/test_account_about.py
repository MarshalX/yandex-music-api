from typing import Dict

from yandex_music import AccountAbout, Client, JSONType


class TestAccountAbout:
    uid = 1234567
    login = 'test_login'
    email = 'test@example.com'
    public_id = 'public_id_123'
    public_name = 'Тестовое имя'
    avatar_id = '0/0-0'
    has_plus = True
    has_music_subscription = True
    is_child = False
    service_available = True
    geo_region_iso = 'ZZ'
    user_session_region_iso = 'ZZ'
    options = ['test-option']

    def test_expected_values(self, account_about: AccountAbout) -> None:
        assert account_about.uid == self.uid
        assert account_about.login == self.login
        assert account_about.email == self.email
        assert account_about.public_id == self.public_id
        assert account_about.public_name == self.public_name
        assert account_about.avatar_id == self.avatar_id
        assert account_about.has_plus is True
        assert account_about.has_music_subscription is True
        assert account_about.is_child is False
        assert account_about.service_available is True
        assert account_about.geo_region_iso == self.geo_region_iso
        assert account_about.user_session_region_iso == self.user_session_region_iso
        assert account_about.options == self.options

    def test_de_json_none(self, client: Client) -> None:
        assert AccountAbout.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert AccountAbout.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'uid': self.uid}

        result = AccountAbout.de_json(json_dict, client)

        assert result is not None
        assert result.uid == self.uid

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'uid': self.uid,
            'login': self.login,
            'email': self.email,
            'publicId': self.public_id,
            'publicName': self.public_name,
            'avatarId': self.avatar_id,
            'hasPlus': self.has_plus,
            'hasMusicSubscription': self.has_music_subscription,
            'isChild': self.is_child,
            'serviceAvailable': self.service_available,
            'geoRegionIso': self.geo_region_iso,
            'userSessionRegionIso': self.user_session_region_iso,
            'options': list(self.options),
        }

        result = AccountAbout.de_json(json_dict, client)

        assert result is not None
        assert result.uid == self.uid
        assert result.login == self.login
        assert result.email == self.email
        assert result.public_id == self.public_id
        assert result.public_name == self.public_name
        assert result.avatar_id == self.avatar_id
        assert result.has_plus is True
        assert result.has_music_subscription is True
        assert result.is_child is False
        assert result.service_available is True
        assert result.geo_region_iso == self.geo_region_iso
        assert result.user_session_region_iso == self.user_session_region_iso
        assert result.options == self.options

    def test_equality(self) -> None:
        a = AccountAbout(uid=self.uid)
        b = AccountAbout(uid=999)
        c = AccountAbout(uid=self.uid)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
