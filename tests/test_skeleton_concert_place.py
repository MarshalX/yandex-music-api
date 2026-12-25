from typing import Dict

from yandex_music import Client, JSONType, SkeletonConcertMap, SkeletonConcertPlace, SkeletonMetroStation


class TestSkeletonConcertPlace:
    place = 'Тестовый зал'
    city = 'Тестоград'
    address = 'Тестовая улица, 1'

    def test_expected_values(
        self,
        skeleton_concert_place: SkeletonConcertPlace,
        skeleton_metro_station: SkeletonMetroStation,
        skeleton_concert_map: SkeletonConcertMap,
    ) -> None:
        assert skeleton_concert_place.place == self.place
        assert skeleton_concert_place.city == self.city
        assert skeleton_concert_place.address == self.address
        assert skeleton_concert_place.metro_stations == [skeleton_metro_station]
        assert skeleton_concert_place.map == skeleton_concert_map

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonConcertPlace.de_json({}, client) is None

    def test_de_json_all(
        self, client: Client, skeleton_metro_station: SkeletonMetroStation, skeleton_concert_map: SkeletonConcertMap
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'place': self.place,
            'city': self.city,
            'address': self.address,
            'metroStations': [skeleton_metro_station.to_dict()],
            'map': skeleton_concert_map.to_dict(),
        }

        result = SkeletonConcertPlace.de_json(json_dict, client)

        assert result is not None
        assert result.place == self.place
        assert result.city == self.city
        assert result.address == self.address
        assert result.metro_stations == [skeleton_metro_station]
        assert result.map == skeleton_concert_map

    def test_equality(self) -> None:
        a = SkeletonConcertPlace(place=self.place, city=self.city, address=self.address)
        b = SkeletonConcertPlace(place='other', city=self.city, address=self.address)
        c = SkeletonConcertPlace(place=self.place, city=self.city, address=self.address)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
