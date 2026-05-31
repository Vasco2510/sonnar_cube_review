"""Tests unitarios para la entidad Transaction."""

import pytest
from datetime import datetime, timezone

from src.domain.entities.transaction import Transaction


class TestTransactionCreation:
    """Pruebas de construccion valida de Transaction."""

    def test_create_valid_transaction(self):
        """Debe crear una Transaction con datos validos."""
        tx = Transaction(amount=100.0, card_number="4321", restaurant_code="REST01")
        assert tx.amount == 100.0
        assert tx.card_number == "4321"
        assert tx.restaurant_code == "REST01"
        assert isinstance(tx.timestamp, datetime)

    def test_timestamp_defaults_to_utc_now(self):
        """El timestamp debe ser UTC por defecto."""
        tx = Transaction(amount=50.0, card_number="1234", restaurant_code="REST02")
        assert tx.timestamp.tzinfo is not None

    def test_custom_timestamp_is_preserved(self):
        """Debe conservar un timestamp personalizado."""
        ts = datetime(2025, 1, 15, 12, 0, 0, tzinfo=timezone.utc)
        tx = Transaction(amount=200.0, card_number="9999", restaurant_code="REST03", timestamp=ts)
        assert tx.timestamp == ts


class TestTransactionValidation:
    """Pruebas de validacion de reglas de negocio."""

    def test_negative_amount_raises_value_error(self):
        """Un monto negativo debe lanzar ValueError."""
        with pytest.raises(ValueError, match="monto debe ser positivo"):
            Transaction(amount=-10.0, card_number="1111", restaurant_code="REST01")

    def test_zero_amount_raises_value_error(self):
        """Un monto de cero debe lanzar ValueError."""
        with pytest.raises(ValueError, match="monto debe ser positivo"):
            Transaction(amount=0.0, card_number="1111", restaurant_code="REST01")

    def test_empty_card_number_raises_value_error(self):
        """Un numero de tarjeta vacio debe lanzar ValueError."""
        with pytest.raises(ValueError, match="numero de tarjeta"):
            Transaction(amount=100.0, card_number="", restaurant_code="REST01")

    def test_blank_card_number_raises_value_error(self):
        """Un numero de tarjeta con solo espacios debe lanzar ValueError."""
        with pytest.raises(ValueError, match="numero de tarjeta"):
            Transaction(amount=100.0, card_number="   ", restaurant_code="REST01")

    def test_empty_restaurant_code_raises_value_error(self):
        """Un codigo de restaurante vacio debe lanzar ValueError."""
        with pytest.raises(ValueError, match="codigo de restaurante"):
            Transaction(amount=100.0, card_number="1234", restaurant_code="")

    def test_blank_restaurant_code_raises_value_error(self):
        """Un codigo de restaurante con solo espacios debe lanzar ValueError."""
        with pytest.raises(ValueError, match="codigo de restaurante"):
            Transaction(amount=100.0, card_number="1234", restaurant_code="  ")


class TestTransactionSerialization:
    """Pruebas de serializacion y deserializacion."""

    def test_to_dict_returns_correct_keys(self):
        """to_dict debe retornar todas las claves requeridas."""
        tx = Transaction(amount=150.0, card_number="5678", restaurant_code="REST04")
        result = tx.to_dict()
        assert set(result.keys()) == {"amount", "card_number", "restaurant_code", "timestamp"}

    def test_to_dict_amount_is_float(self):
        """El monto en el dict debe ser float."""
        tx = Transaction(amount=99.99, card_number="0001", restaurant_code="REST05")
        assert isinstance(tx.to_dict()["amount"], float)

    def test_to_dict_timestamp_is_iso_string(self):
        """El timestamp debe ser una cadena ISO 8601."""
        tx = Transaction(amount=50.0, card_number="0002", restaurant_code="REST06")
        ts_str = tx.to_dict()["timestamp"]
        # Debe poder parsearse de vuelta
        parsed = datetime.fromisoformat(ts_str)
        assert isinstance(parsed, datetime)

    def test_from_dict_roundtrip(self):
        """from_dict(to_dict(tx)) debe reproducir la misma transaccion."""
        original = Transaction(
            amount=250.0,
            card_number="1234",
            restaurant_code="REST07",
            timestamp=datetime(2025, 6, 1, 10, 30, 0, tzinfo=timezone.utc),
        )
        restored = Transaction.from_dict(original.to_dict())
        assert restored.amount == original.amount
        assert restored.card_number == original.card_number
        assert restored.restaurant_code == original.restaurant_code
        assert restored.timestamp == original.timestamp

    def test_from_dict_missing_key_raises_key_error(self):
        """Deserializar un dict incompleto debe lanzar KeyError."""
        with pytest.raises(KeyError):
            Transaction.from_dict({"amount": 100.0, "card_number": "1234"})

    def test_from_dict_invalid_amount_raises_value_error(self):
        """Deserializar con monto invalido debe lanzar ValueError."""
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).isoformat()
        with pytest.raises(ValueError):
            Transaction.from_dict({
                "amount": -5.0,
                "card_number": "1234",
                "restaurant_code": "REST01",
                "timestamp": ts,
            })
