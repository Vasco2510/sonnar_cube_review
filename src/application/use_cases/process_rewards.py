"""
ProcessRewards - Caso de uso del lado consumidor.

Orquesta el flujo: recibe un mensaje JSON de la cola, lo deserializa
a una Transaction, calcula las recompensas via RewardsService
y registra el resultado. No sabe nada del broker concreto.
"""

import json
import logging

from src.domain.entities.transaction import Transaction
from src.domain.services.rewards_service import RewardsService, RewardsResult
from src.application.ports.message_consumer_port import MessageConsumerPort

logger = logging.getLogger(__name__)

QUEUE_NAME = "restaurant_transactions"


class ProcessRewards:
    """Caso de uso: procesar recompensas a partir de un evento de transaccion.

    Suscribe al broker via el puerto consumidor y, por cada mensaje recibido,
    deserializa la transaccion, calcula puntos/cashback y registra el resultado.
    """

    def __init__(
        self,
        consumer: MessageConsumerPort,
        rewards_service: RewardsService,
    ) -> None:
        """Inicializa el caso de uso con sus dependencias inyectadas.

        Args:
            consumer: Adaptador concreto que implementa MessageConsumerPort.
            rewards_service: Servicio de dominio para calcular recompensas.
        """
        self._consumer = consumer
        self._rewards_service = rewards_service

    def execute(self) -> None:
        """Inicia la escucha de la cola y procesa cada mensaje recibido."""
        logger.info("Iniciando consumo de cola '%s'...", QUEUE_NAME)
        self._consumer.consume(queue=QUEUE_NAME, callback=self._handle_message)

    def _handle_message(self, raw_message: str) -> RewardsResult:
        """Procesa un mensaje crudo recibido del broker.

        Deserializa el JSON, calcula las recompensas y registra el resultado.

        Args:
            raw_message: Cuerpo del mensaje en formato JSON string.

        Returns:
            RewardsResult con puntos y cashback calculados.

        Raises:
            ValueError: Si el mensaje no puede deserializarse correctamente.
            KeyError: Si el mensaje no contiene los campos requeridos.
        """
        data = json.loads(raw_message)
        transaction = Transaction.from_dict(data)
        result = self._rewards_service.calculate(transaction)

        logger.info(
            "Recompensas calculadas | tarjeta=%s | puntos=%.2f | cashback=%.2f",
            result.card_number,
            result.points_earned,
            result.cashback_earned,
        )
        return result
