"""
MessageProducerPort - Puerto de salida (driving port) para publicar mensajes.

Define el contrato que cualquier adaptador de mensajeria (RabbitMQ, Kafka, etc.)
debe cumplir. La capa de aplicacion solo conoce esta interfaz, nunca el broker concreto.
"""

from abc import ABC, abstractmethod


class MessageProducerPort(ABC):
    """Interfaz abstracta para publicar mensajes en un broker de mensajeria.

    Cualquier adaptador concreto (RabbitMQ, Kafka, SQS, etc.) debe heredar
    de esta clase e implementar el metodo `publish`.
    """

    @abstractmethod
    def publish(self, queue: str, message: str) -> None:
        """Publica un mensaje serializado en la cola/topic indicado.

        Args:
            queue: Nombre de la cola o topic destino.
            message: Cuerpo del mensaje en formato string (tipicamente JSON).

        Raises:
            ConnectionError: Si no es posible conectar con el broker.
            RuntimeError: Si ocurre un error al publicar el mensaje.
        """
