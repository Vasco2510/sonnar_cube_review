"""
main_producer.py - Punto de entrada del sistema del restaurante.

Ensambla todas las piezas (dominio + aplicacion + infraestructura)
y publica una transaccion de consumo en RabbitMQ.
"""

import logging
from datetime import datetime, timezone

from src.domain.entities.transaction import Transaction
from src.application.use_cases.register_transaction import RegisterTransaction
from src.infrastructure.rabbitmq.rabbit_producer import RabbitMQProducerAdapter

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
    """Ensambla las dependencias y ejecuta el caso de uso productor."""
    # 1. Infraestructura: adaptador concreto de RabbitMQ
    producer = RabbitMQProducerAdapter(
        host=RABBIT_HOST,
        port=RABBIT_PORT,
        username=RABBIT_USER,
        password=RABBIT_PASS,
        virtual_host=RABBIT_VHOST,
    )

    # 2. Aplicacion: caso de uso con el productor inyectado
    use_case = RegisterTransaction(producer=producer)

    # 3. Dominio: transaccion de ejemplo
    transaction = Transaction(
        amount=250.00,
        card_number="4321",
        restaurant_code="REST_LAB8",
        timestamp=datetime.now(timezone.utc),
    )

    # 4. Ejecutar
    use_case.execute(transaction)
    print(f"[OK] Transaccion publicada: restaurante={transaction.restaurant_code}, monto={transaction.amount}")


if __name__ == "__main__":
    main()
