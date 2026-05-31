"""
Entidad Transaction - Nucleo del dominio.

Representa un consumo realizado en un restaurante afiliado.
No depende de ninguna libreria externa ni de infraestructura.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Transaction:
    """Representa una transaccion de consumo en un restaurante afiliado.

    Attributes:
        amount: Monto consumido (en unidades monetarias).
        card_number: Numero de tarjeta del cliente (ultimos 4 digitos visibles).
        restaurant_code: Codigo unico del restaurante afiliado.
        timestamp: Momento exacto de la transaccion (UTC).
    """

    amount: float
    card_number: str
    restaurant_code: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """Valida las reglas de negocio basicas al construir la entidad."""
        if self.amount <= 0:
            raise ValueError(f"El monto debe ser positivo, se recibio: {self.amount}")
        if not self.card_number or not self.card_number.strip():
            raise ValueError("El numero de tarjeta no puede estar vacio.")
        if not self.restaurant_code or not self.restaurant_code.strip():
            raise ValueError("El codigo de restaurante no puede estar vacio.")

    def to_dict(self) -> dict:
        """Serializa la transaccion a un diccionario (para envio por mensajeria).

        Returns:
            dict con los campos de la transaccion, timestamp en formato ISO 8601.
        """
        return {
            "amount": self.amount,
            "card_number": self.card_number,
            "restaurant_code": self.restaurant_code,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        """Deserializa un diccionario (recibido por mensajeria) a una Transaction.

        Args:
            data: Diccionario con los campos de la transaccion.

        Returns:
            Instancia de Transaction.

        Raises:
            KeyError: Si falta alguno de los campos requeridos.
            ValueError: Si el monto es invalido.
        """
        return cls(
            amount=float(data["amount"]),
            card_number=str(data["card_number"]),
            restaurant_code=str(data["restaurant_code"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
        )
