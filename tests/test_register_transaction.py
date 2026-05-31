"""Tests unitarios para el caso de uso RegisterTransaction."""

import json
import pytest
from unittest.mock import MagicMock, call
from datetime import datetime, timezone

from src.domain.entities.transaction import Transaction
from src.application.ports.message_producer_port import MessageProducerPort
from src.application.use_cases.register_transaction import RegisterTransaction, QUEUE_NAME


@pytest.fixture
def mock_producer() -> MagicMock:
    """Mock del puerto productor."""
    return MagicMock(spec=MessageProducerPort)


@pytest.fixture
def use_case(mock_producer) -> RegisterTransaction:
    """Instancia del caso de uso con productor mockeado."""
    return RegisterTransaction(producer=mock_producer)


@pytest.fixture
def sample_transaction() -> Transaction:
    """Transaccion de ejemplo para los tests."""
    return Transaction(
        amount=150.0,
        card_number="4321",
        restaurant_code="REST01",
        timestamp=datetime(2025, 6, 1, 10, 0, 0, tzinfo=timezone.utc),
    )


class TestRegisterTransactionExecute:
    """Pruebas del metodo execute del caso de uso."""

    def test_execute_calls_producer_publish(self, use_case, mock_producer, sample_transaction):
        """execute() debe llamar a producer.publish exactamente una vez."""
        use_case.execute(sample_transaction)
        mock_producer.publish.assert_called_once()

    def test_execute_publishes_to_correct_queue(self, use_case, mock_producer, sample_transaction):
        """El mensaje debe publicarse en la cola correcta."""
        use_case.execute(sample_transaction)
        args, kwargs = mock_producer.publish.call_args
        assert kwargs.get("queue", args[0] if args else None) == QUEUE_NAME

    def test_execute_publishes_valid_json(self, use_case, mock_producer, sample_transaction):
        """El mensaje publicado debe ser JSON valido."""
        use_case.execute(sample_transaction)
        _, kwargs = mock_producer.publish.call_args
        message = kwargs.get("message")
        parsed = json.loads(message)
        assert isinstance(parsed, dict)

    def test_execute_payload_contains_amount(self, use_case, mock_producer, sample_transaction):
        """El JSON publicado debe contener el monto correcto."""
        use_case.execute(sample_transaction)
        _, kwargs = mock_producer.publish.call_args
        payload = json.loads(kwargs["message"])
        assert payload["amount"] == sample_transaction.amount

    def test_execute_payload_contains_card_number(self, use_case, mock_producer, sample_transaction):
        """El JSON publicado debe contener el numero de tarjeta."""
        use_case.execute(sample_transaction)
        _, kwargs = mock_producer.publish.call_args
        payload = json.loads(kwargs["message"])
        assert payload["card_number"] == sample_transaction.card_number

    def test_execute_payload_contains_restaurant_code(self, use_case, mock_producer, sample_transaction):
        """El JSON publicado debe contener el codigo de restaurante."""
        use_case.execute(sample_transaction)
        _, kwargs = mock_producer.publish.call_args
        payload = json.loads(kwargs["message"])
        assert payload["restaurant_code"] == sample_transaction.restaurant_code

    def test_execute_payload_contains_timestamp(self, use_case, mock_producer, sample_transaction):
        """El JSON publicado debe contener el timestamp."""
        use_case.execute(sample_transaction)
        _, kwargs = mock_producer.publish.call_args
        payload = json.loads(kwargs["message"])
        assert "timestamp" in payload

    def test_execute_propagates_connection_error(self, use_case, mock_producer, sample_transaction):
        """Si el productor lanza ConnectionError, debe propagarse."""
        mock_producer.publish.side_effect = ConnectionError("Broker no disponible")
        with pytest.raises(ConnectionError):
            use_case.execute(sample_transaction)

    def test_execute_propagates_runtime_error(self, use_case, mock_producer, sample_transaction):
        """Si el productor lanza RuntimeError, debe propagarse."""
        mock_producer.publish.side_effect = RuntimeError("Error al publicar")
        with pytest.raises(RuntimeError):
            use_case.execute(sample_transaction)
