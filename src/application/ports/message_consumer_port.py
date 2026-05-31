"""
MessageConsumerPort - Puerto de entrada (driven port) para consumir mensajes.

Define el contrato que cualquier adaptador consumidor debe cumplir.
La capa de aplicacion invoca `consume` pasando un callback que procesa cada mensaje.
"""

from abc import ABC, abstractmethod
from typing import Callable


class MessageConsumerPort(ABC):
    """Interfaz abstracta para consumir mensajes de un broker de mensajeria.

    El patron de diseno es: el consumidor llama a `consume` con un callback,
    y el adaptador concreto invoca ese callback por cada mensaje recibido.
    """

    @abstractmethod
    def consume(self, queue: str, callback: Callable[[str], None]) -> None:
        """Suscribe un callback para procesar mensajes de una cola/topic.

        Args:
            queue: Nombre de la cola o topic a escuchar.
            callback: Funcion que recibe el cuerpo del mensaje (string/JSON)
                      y lo procesa. Es invocada una vez por cada mensaje.

        Raises:
            ConnectionError: Si no es posible conectar con el broker.
            RuntimeError: Si ocurre un error durante el consumo.
        """
