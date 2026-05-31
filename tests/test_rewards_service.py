"""Tests unitarios para RewardsService."""

import pytest
from datetime import datetime, timezone

from src.domain.entities.transaction import Transaction
from src.domain.services.rewards_service import RewardsService, RewardsResult, POINTS_RATE, CASHBACK_RATE


@pytest.fixture
def service() -> RewardsService:
    """Instancia del servicio reutilizable en todos los tests."""
    return RewardsService()


@pytest.fixture
def base_transaction() -> Transaction:
    """Transaccion base para tests de calculo."""
    return Transaction(
        amount=100.0,
        card_number="4321",
        restaurant_code="REST01",
        timestamp=datetime(2025, 6, 1, 12, 0, 0, tzinfo=timezone.utc),
    )


class TestRewardsCalculation:
    """Pruebas del calculo de puntos y cashback."""

    def test_calculate_returns_rewards_result(self, service, base_transaction):
        """calculate() debe retornar una instancia de RewardsResult."""
        result = service.calculate(base_transaction)
        assert isinstance(result, RewardsResult)

    def test_points_earned_for_100(self, service, base_transaction):
        """100 unidades deben generar 10.0 puntos (rate=0.10)."""
        result = service.calculate(base_transaction)
        assert result.points_earned == 10.0

    def test_cashback_earned_for_100(self, service, base_transaction):
        """100 unidades deben generar 5.0 de cashback (rate=0.05)."""
        result = service.calculate(base_transaction)
        assert result.cashback_earned == 5.0

    def test_card_number_preserved(self, service, base_transaction):
        """El numero de tarjeta debe trasladarse al resultado."""
        result = service.calculate(base_transaction)
        assert result.card_number == base_transaction.card_number

    def test_restaurant_code_preserved(self, service, base_transaction):
        """El codigo de restaurante debe trasladarse al resultado."""
        result = service.calculate(base_transaction)
        assert result.restaurant_code == base_transaction.restaurant_code

    def test_points_scale_with_amount(self, service):
        """Los puntos deben escalar linealmente con el monto."""
        tx = Transaction(amount=200.0, card_number="0001", restaurant_code="REST02")
        result = service.calculate(tx)
        assert result.points_earned == round(200.0 * POINTS_RATE, 2)

    def test_cashback_scale_with_amount(self, service):
        """El cashback debe escalar linealmente con el monto."""
        tx = Transaction(amount=200.0, card_number="0001", restaurant_code="REST02")
        result = service.calculate(tx)
        assert result.cashback_earned == round(200.0 * CASHBACK_RATE, 2)

    def test_small_amount_rounding(self, service):
        """Montos con decimales deben redondearse a 2 cifras."""
        tx = Transaction(amount=33.33, card_number="0002", restaurant_code="REST03")
        result = service.calculate(tx)
        # 33.33 * 0.10 = 3.333 -> round a 2 decimales = 3.33
        assert result.points_earned == round(33.33 * POINTS_RATE, 2)
        assert result.cashback_earned == round(33.33 * CASHBACK_RATE, 2)

    def test_large_amount(self, service):
        """Montos grandes deben calcularse correctamente."""
        tx = Transaction(amount=9999.99, card_number="9999", restaurant_code="REST99")
        result = service.calculate(tx)
        assert result.points_earned == round(9999.99 * POINTS_RATE, 2)
        assert result.cashback_earned == round(9999.99 * CASHBACK_RATE, 2)


class TestRewardsResultImmutability:
    """Pruebas de que RewardsResult es inmutable (frozen dataclass)."""

    def test_cannot_modify_points(self, service, base_transaction):
        """No debe poder modificarse points_earned post-construccion."""
        result = service.calculate(base_transaction)
        with pytest.raises(Exception):
            result.points_earned = 999.0  # type: ignore[misc]

    def test_cannot_modify_cashback(self, service, base_transaction):
        """No debe poder modificarse cashback_earned post-construccion."""
        result = service.calculate(base_transaction)
        with pytest.raises(Exception):
            result.cashback_earned = 999.0  # type: ignore[misc]
