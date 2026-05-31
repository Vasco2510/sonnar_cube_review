"""Tests unitarios para RabbitMQProducerAdapter y RabbitMQConsumerAdapter.

Se usa unittest.mock.patch para simular pika.BlockingConnection
y evitar cualquier conexion real de red.
"""

import pytest
from unittest.mock import MagicMock, patch, call

from src.infrastructure.rabbitmq.rabbit_producer import RabbitMQProducerAdapter
from src.infrastructure.rabbitmq.rabbit_consumer import RabbitMQConsumerAdapter


# ---------------------------------------------------------------------------
# Fixtures comunes
# ---------------------------------------------------------------------------

@pytest.fixture
def producer() -> RabbitMQProducerAdapter:
    return RabbitMQProducerAdapter(
        host="localhost", port=5672, username="guest", password="guest"
    )


@pytest.fixture
def consumer() -> RabbitMQConsumerAdapter:
    return RabbitMQConsumerAdapter(
        host="localhost", port=5672, username="guest", password="guest"
    )


@pytest.fixture
def mock_channel() -> MagicMock:
    return MagicMock()


@pytest.fixture
def mock_connection(mock_channel) -> MagicMock:
    conn = MagicMock()
    conn.is_closed = False
    conn.channel.return_value = mock_channel
    return conn


# ---------------------------------------------------------------------------
# Tests del Productor
# ---------------------------------------------------------------------------

class TestRabbitMQProducerAdapter:

    def test_publish_declares_queue(self, producer, mock_connection, mock_channel):
        """publish() debe declarar la cola como durable."""
        with patch("pika.BlockingConnection", return_value=mock_connection):
            producer.publish(queue="test_q", message='{"amount": 100}')
        mock_channel.queue_declare.assert_called_once_with(queue="test_q", durable=True)

    def test_publish_calls_basic_publish(self, producer, mock_connection, mock_channel):
        """publish() debe llamar a basic_publish con el mensaje codificado."""
        with patch("pika.BlockingConnection", return_value=mock_connection):
            producer.publish(queue="test_q", message='{"amount": 100}')
        mock_channel.basic_publish.assert_called_once()

    def test_publish_sends_correct_body(self, producer, mock_connection, mock_channel):
        """El cuerpo del mensaje debe estar en UTF-8."""
        msg = '{"amount": 99.5}'
        with patch("pika.BlockingConnection", return_value=mock_connection):
            producer.publish(queue="test_q", message=msg)
        _, kwargs = mock_channel.basic_publish.call_args
        assert kwargs["body"] == msg.encode("utf-8")

    def test_publish_sends_to_correct_queue(self, producer, mock_connection, mock_channel):
        """basic_publish debe usar el routing_key correcto."""
        with patch("pika.BlockingConnection", return_value=mock_connection):
            producer.publish(queue="mi_cola", message="{}")
        _, kwargs = mock_channel.basic_publish.call_args
        assert kwargs["routing_key"] == "mi_cola"

    def test_publish_closes_connection(self, producer, mock_connection, mock_channel):
        """La conexion debe cerrarse en el bloque finally."""
        with patch("pika.BlockingConnection", return_value=mock_connection):
            producer.publish(queue="test_q", message="{}")
        mock_connection.close.assert_called_once()

    def test_publish_closes_connection_on_error(self, producer, mock_connection, mock_channel):
        """La conexion debe cerrarse incluso si basic_publish lanza excepcion."""
        mock_channel.basic_publish.side_effect = Exception("fallo")
        with patch("pika.BlockingConnection", return_value=mock_connection):
            with pytest.raises(Exception):
                producer.publish(queue="test_q", message="{}")
        mock_connection.close.assert_called_once()

    def test_publish_raises_connection_error_on_amqp_failure(self, producer):
        """AMQPConnectionError debe convertirse en ConnectionError."""
        from pika.exceptions import AMQPConnectionError
        with patch("pika.BlockingConnection", side_effect=AMQPConnectionError("sin broker")):
            with pytest.raises(ConnectionError, match="RabbitMQ"):
                producer.publish(queue="test_q", message="{}")

    def test_get_connection_params_uses_correct_host(self, producer):
        """Los parametros de conexion deben reflejar el host configurado."""
        params = producer._get_connection_params()
        assert params.host == "localhost"

    def test_get_connection_params_uses_correct_port(self, producer):
        """Los parametros de conexion deben reflejar el puerto configurado."""
        params = producer._get_connection_params()
        assert params.port == 5672


# ---------------------------------------------------------------------------
# Tests del Consumidor
# ---------------------------------------------------------------------------

class TestRabbitMQConsumerAdapter:

    def test_consume_declares_queue(self, consumer, mock_connection, mock_channel):
        """consume() debe declarar la cola como durable."""
        mock_channel.start_consuming.side_effect = KeyboardInterrupt
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: None)
        mock_channel.queue_declare.assert_called_once_with(queue="test_q", durable=True)

    def test_consume_sets_qos(self, consumer, mock_connection, mock_channel):
        """consume() debe configurar prefetch_count=1."""
        mock_channel.start_consuming.side_effect = KeyboardInterrupt
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: None)
        mock_channel.basic_qos.assert_called_once_with(prefetch_count=1)

    def test_consume_calls_basic_consume(self, consumer, mock_connection, mock_channel):
        """consume() debe registrar un on_message_callback."""
        mock_channel.start_consuming.side_effect = KeyboardInterrupt
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: None)
        mock_channel.basic_consume.assert_called_once()

    def test_consume_calls_start_consuming(self, consumer, mock_connection, mock_channel):
        """consume() debe iniciar el loop de consumo."""
        mock_channel.start_consuming.side_effect = KeyboardInterrupt
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: None)
        mock_channel.start_consuming.assert_called_once()

    def test_consume_closes_connection_on_keyboard_interrupt(self, consumer, mock_connection, mock_channel):
        """La conexion debe cerrarse si el usuario presiona CTRL+C."""
        mock_channel.start_consuming.side_effect = KeyboardInterrupt
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: None)
        mock_connection.close.assert_called_once()

    def test_consume_raises_connection_error_on_amqp_failure(self, consumer):
        """AMQPConnectionError debe convertirse en ConnectionError."""
        from pika.exceptions import AMQPConnectionError
        with patch("pika.BlockingConnection", side_effect=AMQPConnectionError("sin broker")):
            with pytest.raises(ConnectionError, match="RabbitMQ"):
                consumer.consume(queue="test_q", callback=lambda msg: None)

    def test_on_message_acks_on_success(self, consumer, mock_connection, mock_channel):
        """El callback interno debe hacer ack si el callback del caso de uso no falla."""
        captured_callback = {}

        def fake_basic_consume(queue, on_message_callback):
            captured_callback["fn"] = on_message_callback

        mock_channel.basic_consume.side_effect = fake_basic_consume
        mock_channel.start_consuming.side_effect = KeyboardInterrupt

        received = []
        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=lambda msg: received.append(msg))

        # Simular llegada de mensaje
        fake_method = MagicMock()
        fake_method.delivery_tag = 42
        captured_callback["fn"](mock_channel, fake_method, None, b'{"amount": 100}')

        assert received == ['{"amount": 100}']
        mock_channel.basic_ack.assert_called_once_with(delivery_tag=42)

    def test_on_message_nacks_on_callback_error(self, consumer, mock_connection, mock_channel):
        """El callback interno debe hacer nack si el callback del caso de uso falla."""
        captured_callback = {}

        def fake_basic_consume(queue, on_message_callback):
            captured_callback["fn"] = on_message_callback

        mock_channel.basic_consume.side_effect = fake_basic_consume
        mock_channel.start_consuming.side_effect = KeyboardInterrupt

        def failing_callback(msg):
            raise ValueError("mensaje invalido")

        with patch("pika.BlockingConnection", return_value=mock_connection):
            consumer.consume(queue="test_q", callback=failing_callback)

        fake_method = MagicMock()
        fake_method.delivery_tag = 7
        captured_callback["fn"](mock_channel, fake_method, None, b"bad")

        mock_channel.basic_nack.assert_called_once_with(delivery_tag=7, requeue=False)

    def test_get_connection_params_uses_correct_host(self, consumer):
        """Los parametros deben reflejar el host configurado."""
        params = consumer._get_connection_params()
        assert params.host == "localhost"
