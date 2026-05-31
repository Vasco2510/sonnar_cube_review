"""
RegisterTransaction - Caso de uso del lado productor.

Orquesta el flujo: recibe una Transaction, la serializa a JSON
y la delega al puerto productor para que sea publicada en la cola.
No sabe nada de RabbitMQ ni de ningun broker concreto.
"""

import json
import logging

from src.domain.entities.transaction import Transaction
from src.application.ports.message_producer_port import MessageProducerPort

logger = logging.getLogger(__name__)

QUEUE_NAME = "restaurant_transactions"


class RegisterTransaction:
    """Caso de uso: registrar una transaccion publicando un evento.

    Recibe una transaccion de consumo y la publica como mensaje
    en la cola de mensajeria a traves del puerto productor.
    """

    def __init__(self, producer: MessageProducerPort) -> None:
        """Inicializa el caso de uso con un productor inyectado.

        Args:
            producer: Adaptador concreto que implementa MessageProducerPort.
        """
        self._producer = producer

    def execute(self, transaction: Transaction) -> None:
        """Serializa la transaccion y la publica en la cola.

        Args:
            transaction: La transaccion a registrar como evento.

        Raises:
            ConnectionError: Si el productor no puede conectar con el broker.
            RuntimeError: Si ocurre un error al publicar.
        """
        payload = json.dumps(transaction.to_dict())
        logger.info(
            "Publicando transaccion | restaurante=%s | monto=%.2f",
            transaction.restaurant_code,
            transaction.amount,
        )
        self._producer.publish(queue=QUEUE_NAME, message=payload)
        logger.info("Transaccion publicada exitosamente en cola '%s'.", QUEUE_NAME)
