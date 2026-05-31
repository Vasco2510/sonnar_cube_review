"""Tests unitarios para el caso de uso ProcessRewards."""

import json
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timezone

from src.domain.entities.transaction import Transaction
from src.domain.services.rewards_service import RewardsService
from src.application.ports.message_consumer_port import MessageConsumerPort
from src.application.use_cases.process_rewards import ProcessRewards, QUEUE_NAME


@pytest.fixture
def mock_consumer() -> MagicMock:
    """Mock del puerto consumidor."""
    return MagicMock(spec=MessageConsumerPort)


@pytest.fixture
def rewards_service() -> RewardsService:
    """Instancia real del servicio de recompensas (es puro, no necesita mock)."""
    return RewardsService()


@pytest.fixture
def use_case(mock_consumer, rewards_service) -> ProcessRewards:
    """Instancia del caso de uso con dependencias inyectadas."""
    return ProcessRewards(consumer=mock_consumer, rewards_service=rewards_service)


@pytest.fixture
def valid_message() -> str:
    """Mensaje JSON valido simulando lo que llega del broker."""
    tx = Transaction(
        amount=200.0,
        card_number="9876",
        restaurant_code="REST02",
        timestamp=datetime(2025, 6, 1, 15, 0, 0, tzinfo=timezone.utc),
    )
    return json.dumps(tx.to_dict())


class TestProcessRewardsExecute:
    """Pruebas del metodo execute (inicio del consumo)."""

    def test_execute_calls_consumer_consume(self, use_case, mock_consumer):
        """execute() debe llamar a consumer.consume exactamente una vez."""
        use_case.execute()
        mock_consumer.consume.assert_called_once()

    def test_execute_consumes_correct_queue(self, use_case, mock_consumer):
        """El consumo debe suscribirse a la cola correcta."""
        use_case.execute()
        args, kwargs = mock_consumer.consume.call_args
        queue = kwargs.get("queue", args[0] if args else None)
        assert queue == QUEUE_NAME

    def test_execute_passes_callback(self, use_case, mock_consumer):
        """execute() debe pasar un callable como callback."""
        use_case.execute()
        _, kwargs = mock_consumer.consume.call_args
        callback = kwargs.get("callback")
        assert callable(callback)


class TestHandleMessage:
    """Pruebas del metodo interno _handle_message."""

    def test_handle_valid_message_returns_rewards_result(self, use_case, valid_message):
        """_handle_message debe retornar un RewardsResult para un mensaje valido."""
        from src.domain.services.rewards_service import RewardsResult
        result = use_case._handle_message(valid_message)
        assert isinstance(result, RewardsResult)

    def test_handle_message_correct_points(self, use_case, valid_message):
        """Los puntos calculados deben ser correctos (200 * 0.10 = 20.0)."""
        result = use_case._handle_message(valid_message)
        assert result.points_earned == 20.0

    def test_handle_message_correct_cashback(self, use_case, valid_message):
        """El cashback calculado debe ser correcto (200 * 0.05 = 10.0)."""
        result = use_case._handle_message(valid_message)
        assert result.cashback_earned == 10.0

    def test_handle_message_correct_card_number(self, use_case, valid_message):
        """El numero de tarjeta debe preservarse en el resultado."""
        result = use_case._handle_message(valid_message)
        assert result.card_number == "9876"

    def test_handle_message_correct_restaurant_code(self, use_case, valid_message):
        """El codigo de restaurante debe preservarse en el resultado."""
        result = use_case._handle_message(valid_message)
        assert result.restaurant_code == "REST02"

    def test_handle_invalid_json_raises_error(self, use_case):
        """Un mensaje con JSON invalido debe lanzar una excepcion."""
        with pytest.raises(Exception):
            use_case._handle_message("esto no es json {{{")

    def test_handle_missing_field_raises_key_error(self, use_case):
        """Un mensaje JSON con campos faltantes debe lanzar KeyError."""
        incomplete = json.dumps({"amount": 100.0, "card_number": "1234"})
        with pytest.raises(KeyError):
            use_case._handle_message(incomplete)

    def test_handle_invalid_amount_raises_value_error(self, use_case):
        """Un mensaje con monto invalido debe lanzar ValueError."""
        bad_msg = json.dumps({
            "amount": -50.0,
            "card_number": "1111",
            "restaurant_code": "REST03",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        with pytest.raises(ValueError):
            use_case._handle_message(bad_msg)
