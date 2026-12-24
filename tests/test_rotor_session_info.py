from typing import Dict

from yandex_music import Client, JSONType, RotorSessionInfo, Wave


class TestRotorSessionInfo:
    id = 'fake-session-id'
    session_type = 'track'
    original_seeds = ['genre:rock', 'bogus:1']
    accepted_seeds = ['genre:rock']
    description_seed = 'genre:rock'
    terminated = False
    incognito = True
    child = False
    allow_explicit = True
    created_at = '2020-01-01T00:00:00Z'
    last_access = '2020-01-02T00:00:00Z'

    def test_expected_values(self, rotor_session_info: RotorSessionInfo, wave: Wave) -> None:
        assert rotor_session_info.id == self.id
        assert rotor_session_info.session_type == self.session_type
        assert rotor_session_info.original_seeds == self.original_seeds
        assert rotor_session_info.accepted_seeds == self.accepted_seeds
        assert rotor_session_info.description_seed == self.description_seed
        assert rotor_session_info.wave == wave
        assert rotor_session_info.terminated is self.terminated
        assert rotor_session_info.incognito is self.incognito
        assert rotor_session_info.child is self.child
        assert rotor_session_info.allow_explicit is self.allow_explicit
        assert rotor_session_info.created_at == self.created_at
        assert rotor_session_info.last_access == self.last_access

    def test_de_json_none(self, client: Client) -> None:
        assert RotorSessionInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RotorSessionInfo.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave: Wave) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'sessionType': self.session_type,
            'originalSeeds': self.original_seeds,
            'acceptedSeeds': self.accepted_seeds,
            'descriptionSeed': self.description_seed,
            'wave': wave.to_dict(),
            'terminated': self.terminated,
            'incognito': self.incognito,
            'child': self.child,
            'allowExplicit': self.allow_explicit,
            'createdAt': self.created_at,
            'lastAccess': self.last_access,
        }

        result = RotorSessionInfo.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.session_type == self.session_type
        assert result.original_seeds == self.original_seeds
        assert result.accepted_seeds == self.accepted_seeds
        assert result.description_seed == self.description_seed
        assert result.wave == wave
        assert result.terminated is self.terminated
        assert result.incognito is self.incognito
        assert result.child is self.child
        assert result.allow_explicit is self.allow_explicit
        assert result.created_at == self.created_at
        assert result.last_access == self.last_access

    def test_equality(self) -> None:
        a = RotorSessionInfo(id=self.id)
        b = RotorSessionInfo(id='other')
        c = RotorSessionInfo(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
