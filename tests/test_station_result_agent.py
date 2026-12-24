from typing import Dict

import pytest

from yandex_music import AdParams, Client, JSONType, RotorSettings, Station, StationResult, WaveAgent


class TestStationResultAgent:
    rup_title = 'Тестовая станция'

    def test_de_json_agent(
        self,
        client: Client,
        station: Station,
        rotor_settings: RotorSettings,
        ad_params: AdParams,
        wave_agent: WaveAgent,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'station': station.to_dict(),
            'settings': rotor_settings.to_dict(),
            'settings2': rotor_settings.to_dict(),
            'adParams': ad_params.to_dict(),
            'agent': wave_agent.to_dict(),
        }

        result = StationResult.de_json(json_dict, client)

        assert result is not None
        assert isinstance(result.agent, WaveAgent)
        assert result.agent == wave_agent
        assert result.settings == rotor_settings
        assert result.ad_params == ad_params

    @pytest.mark.filterwarnings('error')
    def test_de_json_without_settings(self, station: Station, rotor_settings: RotorSettings) -> None:
        json_dict: Dict[str, JSONType] = {
            'station': station.to_dict(),
            'settings2': rotor_settings.to_dict(),
            'rupTitle': self.rup_title,
        }

        result = StationResult.de_json(json_dict, Client(report_unknown_fields=True, strict=True))

        assert result is not None
        assert result.station == station
        assert result.settings is None
        assert result.settings2 == rotor_settings
        assert result.ad_params is None
        assert result.agent is None
        assert result.rup_title == self.rup_title

    def test_positional_arguments(self, station: Station, rotor_settings: RotorSettings, ad_params: AdParams) -> None:
        result = StationResult(
            station, rotor_settings, None, ad_params, 'explanation', ['preroll'], self.rup_title, 'description', 'name'
        )

        assert result.station == station
        assert result.settings == rotor_settings
        assert result.settings2 is None
        assert result.ad_params == ad_params
        assert result.explanation == 'explanation'
        assert result.prerolls == ['preroll']
        assert result.rup_title == self.rup_title
        assert result.rup_description == 'description'
        assert result.custom_name == 'name'
        assert result.agent is None

    def test_equality(self, station: Station, rotor_settings: RotorSettings, wave_agent: WaveAgent) -> None:
        a = StationResult(station, settings2=rotor_settings)
        b = StationResult(station, settings=rotor_settings, settings2=rotor_settings)
        c = StationResult(station, settings2=rotor_settings, agent=wave_agent)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
        assert hash(a) == hash(c)
