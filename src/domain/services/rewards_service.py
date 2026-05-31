"""
RewardsService - Servicio de dominio para calculo de recompensas.

Contiene la logica de negocio pura: cuantos puntos y cuanto cashback
genera una transaccion. No conoce nada de mensajeria ni infraestructura.
"""

from dataclasses import dataclass

from src.domain.entities.transaction import Transaction

# Constantes de negocio (tasa de conversion)
POINTS_RATE = 0.10   # 1 punto por cada 10 unidades monetarias consumidas
CASHBACK_RATE = 0.05  # 5% de cashback sobre el monto consumido


@dataclass(frozen=True)
class RewardsResult:
    """Resultado del calculo de recompensas para una transaccion.

    Attributes:
        card_number: Tarjeta beneficiada.
        points_earned: Puntos acumulados en esta transaccion.
        cashback_earned: Monto de cashback generado.
        restaurant_code: Restaurante donde se realizo el consumo.
    """

    card_number: str
    points_earned: float
    cashback_earned: float
    restaurant_code: str


class RewardsService:
    """Servicio de dominio que calcula las recompensas de una transaccion.

    Reglas de negocio:
    - Puntos: amount * POINTS_RATE (10 puntos por cada 100 unidades)
    - Cashback: amount * CASHBACK_RATE (5% del monto)
    """

    def calculate(self, transaction: Transaction) -> RewardsResult:
        """Calcula los puntos y cashback para una transaccion dada.

        Args:
            transaction: La transaccion a evaluar.

        Returns:
            RewardsResult con los puntos y cashback calculados.
        """
        points = round(transaction.amount * POINTS_RATE, 2)
        cashback = round(transaction.amount * CASHBACK_RATE, 2)

        return RewardsResult(
            card_number=transaction.card_number,
            points_earned=points,
            cashback_earned=cashback,
            restaurant_code=transaction.restaurant_code,
        )
