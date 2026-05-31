"""
RabbitMQProducerAdapter - Adaptador de infraestructura para publicar mensajes.

Implementa MessageProducerPort usando la libreria pika.
Es el UNICO lugar del proyecto que conoce RabbitMQ directamente.
"""

import logging
import pika
from pika.exceptions import AMQPConnectionError, AMQPChannelError

from src.application.ports.message_producer_port import MessageProducerPort

logger = logging.getLogger(__name__)


class RabbitMQProducerAdapter(MessageProducerPort):
    """Adaptador concreto que publica mensajes en RabbitMQ via pika.

    Cada llamada a `publish` abre una conexion, publica el mensaje
    y la cierra de forma limpia. Esto garantiza que no queden
    conexiones huerfanas en caso de error.

    Args:
        host: IP o hostname del servidor RabbitMQ.
        port: Puerto del broker (default 5672).
        username: Usuario de autenticacion.
        password: Contrasena de autenticacion.
        virtual_host: Virtual host de RabbitMQ (default '/').
    """

    def __init__(
        self,
        host: str,
        port: int = 5672,
        username: str = "guest",
        password: str = "guest",
        virtual_host: str = "/",
    ) -> None:
        self._host = host
        self._port = port
        self._virtual_host = virtual_host
        self._credentials = pika.PlainCredentials(username, password)

    def _get_connection_params(self) -> pika.ConnectionParameters:
        """Construye los parametros de conexion."""
        return pika.ConnectionParameters(
            host=self._host,
            port=self._port,
            virtual_host=self._virtual_host,
            credentials=self._credentials,
            connection_attempts=3,
            retry_delay=2,
        )

    def publish(self, queue: str, message: str) -> None:
        """Publica un mensaje en la cola indicada de RabbitMQ.

        Args:
            queue: Nombre de la cola destino.
            message: Cuerpo del mensaje en formato string (JSON).

        Raises:
            ConnectionError: Si no puede conectar con el broker tras los reintentos.
            RuntimeError: Si ocurre un error al declarar la cola o publicar.
        """
        connection = None
        try:
            params = self._get_connection_params()
            connection = pika.BlockingConnection(params)
            channel = connection.channel()

            channel.queue_declare(queue=queue, durable=True)

            channel.basic_publish(
                exchange="",
                routing_key=queue,
                body=message.encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=2),  # mensaje persistente
            )
            logger.info("Mensaje publicado en cola '%s'.", queue)

        except AMQPConnectionError as exc:
            logger.error("No se pudo conectar a RabbitMQ: %s", exc)
            raise ConnectionError(f"Error de conexion con RabbitMQ: {exc}") from exc

        except AMQPChannelError as exc:
            logger.error("Error de canal RabbitMQ: %s", exc)
            raise RuntimeError(f"Error de canal RabbitMQ: {exc}") from exc

        finally:
            if connection and not connection.is_closed:
                connection.close()
