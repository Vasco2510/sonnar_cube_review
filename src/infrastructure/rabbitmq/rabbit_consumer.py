"""
RabbitMQConsumerAdapter - Adaptador de infraestructura para consumir mensajes.

Implementa MessageConsumerPort usando la libreria pika.
Es el UNICO lugar del proyecto que conoce RabbitMQ directamente en el lado consumidor.
"""

import logging
from typing import Callable

import pika
from pika.exceptions import AMQPConnectionError, AMQPChannelError

from src.application.ports.message_consumer_port import MessageConsumerPort

logger = logging.getLogger(__name__)


class RabbitMQConsumerAdapter(MessageConsumerPort):
    """Adaptador concreto que consume mensajes de RabbitMQ via pika.

    Mantiene una conexion persistente mientras escucha la cola.
    Invoca el callback del caso de uso por cada mensaje recibido
    y confirma (ack) el mensaje solo si el callback no lanza excepcion.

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

    def consume(self, queue: str, callback: Callable[[str], None]) -> None:
        """Suscribe el callback a la cola y comienza a escuchar mensajes.

        Bloquea el hilo actual hasta que se interrumpa (KeyboardInterrupt)
        o ocurra un error de conexion irrecuperable.

        Args:
            queue: Nombre de la cola a escuchar.
            callback: Funcion que recibe el cuerpo del mensaje (string JSON).

        Raises:
            ConnectionError: Si no puede conectar con el broker tras los reintentos.
            RuntimeError: Si ocurre un error de canal irrecuperable.
        """
        connection = None
        try:
            params = self._get_connection_params()
            connection = pika.BlockingConnection(params)
            channel = connection.channel()

            channel.queue_declare(queue=queue, durable=True)
            channel.basic_qos(prefetch_count=1)  # procesar de uno en uno

            def _on_message(ch, method, properties, body: bytes) -> None:
                raw = body.decode("utf-8")
                try:
                    callback(raw)
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                except Exception as exc:
                    logger.error("Error procesando mensaje, se rechaza: %s", exc)
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

            channel.basic_consume(queue=queue, on_message_callback=_on_message)
            logger.info("Esperando mensajes en cola '%s'. CTRL+C para salir.", queue)
            channel.start_consuming()

        except AMQPConnectionError as exc:
            logger.error("No se pudo conectar a RabbitMQ: %s", exc)
            raise ConnectionError(f"Error de conexion con RabbitMQ: {exc}") from exc

        except AMQPChannelError as exc:
            logger.error("Error de canal RabbitMQ: %s", exc)
            raise RuntimeError(f"Error de canal RabbitMQ: {exc}") from exc

        except KeyboardInterrupt:
            logger.info("Consumidor detenido por el usuario.")

        finally:
            if connection and not connection.is_closed:
                connection.close()
                logger.info("Conexion RabbitMQ cerrada limpiamente.")
