"""
main_consumer.py - Punto de entrada del microservicio de recompensas.

Ensambla todas las piezas (dominio + aplicacion + infraestructura)
y comienza a escuchar transacciones de RabbitMQ para calcular recompensas.
"""

import logging

from src.domain.services.rewards_service import RewardsService
from src.application.use_cases.process_rewards import ProcessRewards
from src.infrastructure.rabbitmq.rabbit_consumer import RabbitMQConsumerAdapter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# Credenciales del servidor del laboratorio
RABBIT_HOST = "213.199.42.57"
RABBIT_PORT = 5672
RABBIT_USER = "students"
RABBIT_PASS = "Ut3c2026"
RABBIT_VHOST = "/"


def main() -> None:
    """Ensambla las dependencias y ejecuta el caso de uso consumidor."""
    # 1. Infraestructura: adaptador concreto de RabbitMQ
    consumer = RabbitMQConsumerAdapter(
        host=RABBIT_HOST,
        port=RABBIT_PORT,
        username=RABBIT_USER,
        password=RABBIT_PASS,
        virtual_host=RABBIT_VHOST,
    )

    # 2. Dominio: servicio de calculo de recompensas
    rewards_service = RewardsService()

    # 3. Aplicacion: caso de uso con dependencias inyectadas
    use_case = ProcessRewards(consumer=consumer, rewards_service=rewards_service)

    # 4. Ejecutar (bloquea hasta CTRL+C)
    print("[*] Microservicio de recompensas iniciado. Esperando mensajes... (CTRL+C para salir)")
    use_case.execute()


if __name__ == "__main__":
    main()
