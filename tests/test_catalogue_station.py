from typing import Dict

from yandex_music import CatalogueStation, Client, Id, JSONType, StationResult


class TestCatalogueStation:
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_station: CatalogueStation, id_: Id, station_result: StationResult) -> None:
        assert catalogue_station.id == id_
        assert catalogue_station.data == station_result
        assert catalogue_station.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueStation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueStation.de_list([], client) == []

    def test_de_json_all(self, client: Client, id_: Id, station_result: StationResult) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': id_.to_dict(),
            'data': station_result.to_dict(),
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueStation.de_json(json_dict, client)

        assert result is not None
        assert result.id == id_
        assert result.data == station_result
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self, id_: Id, station_result: StationResult) -> None:
        a = CatalogueStation(id=id_, data=station_result)
        b = CatalogueStation(id=None, data=station_result)
        c = CatalogueStation(id=id_, data=station_result)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
