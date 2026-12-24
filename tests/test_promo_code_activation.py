from typing import Dict

from yandex_music import Client, JSONType, PromoCodeActivation


class TestPromoCodeActivation:
    variant_tag = 'variant_1'
    status = 'COMPLETED'
    error_code = 'test_error'
    error_description = 'Тестовая ошибка'
    error_is_retryable = False

    def test_expected_values(self, promo_code_activation: PromoCodeActivation) -> None:
        assert promo_code_activation.variant_tag == self.variant_tag
        assert promo_code_activation.status == self.status
        assert promo_code_activation.error_code == self.error_code
        assert promo_code_activation.error_description == self.error_description
        assert promo_code_activation.error_is_retryable is False

    def test_de_json_none(self, client: Client) -> None:
        assert PromoCodeActivation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoCodeActivation.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'variantTag': self.variant_tag}

        result = PromoCodeActivation.de_json(json_dict, client)

        assert result is not None
        assert result.variant_tag == self.variant_tag

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'variantTag': self.variant_tag,
            'status': self.status,
            'errorCode': self.error_code,
            'errorDescription': self.error_description,
            'errorIsRetryable': self.error_is_retryable,
        }

        result = PromoCodeActivation.de_json(json_dict, client)

        assert result is not None
        assert result.variant_tag == self.variant_tag
        assert result.status == self.status
        assert result.error_code == self.error_code
        assert result.error_description == self.error_description
        assert result.error_is_retryable is False

    def test_equality(self) -> None:
        a = PromoCodeActivation(variant_tag=self.variant_tag, status=self.status)
        b = PromoCodeActivation(variant_tag='other', status=self.status)
        c = PromoCodeActivation(variant_tag=self.variant_tag, status=self.status)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
