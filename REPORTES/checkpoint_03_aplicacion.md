# Checkpoint 3 - Puertos y Casos de Uso (Capa de Aplicacion)

**Status:** Success
**Fecha:** 2026-05-30

---

## Logica Implementada

Para lograr **desacoplar completamente la logica de negocio del broker de mensajeria**, se
implementaron dos interfaces abstractas (ABCs) en `src/application/ports/`:

- `MessageProducerPort` expone el contrato `publish(queue, message)`. Ningun codigo de dominio
  o aplicacion sabe si hay RabbitMQ, Kafka o cualquier otro broker detras. Solo saben que
  existe algo que "publica mensajes".
- `MessageConsumerPort` expone el contrato `consume(queue, callback)`. El patron es de
  inversion de control: el caso de uso entrega un callback y el adaptador lo invoca por cada
  mensaje que llega.

Para lograr **registrar una transaccion como evento**, se implemento `RegisterTransaction` en
`src/application/use_cases/`. Este recibe una `Transaction` (del dominio), la serializa a JSON
via `transaction.to_dict()` y la delega a `MessageProducerPort.publish()`. No toca RabbitMQ
directamente.

Para lograr **procesar recompensas a partir de eventos entrantes**, se implemento `ProcessRewards`
en `src/application/use_cases/`. Este llama a `MessageConsumerPort.consume()` pasando su metodo
interno `_handle_message` como callback. Cuando llega un mensaje, `_handle_message` lo
deserializa via `Transaction.from_dict()` y calcula recompensas via `RewardsService.calculate()`.

---

## Flujo de Dependencias

```
[Broker externo]
      |
      v
RabbitMQProducerAdapter --> implementa --> MessageProducerPort
                                                |
                                                v
                                      RegisterTransaction
                                          |
                                          v
                                     Transaction.to_dict()  --> JSON --> broker

[Broker externo]
      |
      v
RabbitMQConsumerAdapter --> implementa --> MessageConsumerPort
                                                |
                                                v
                                        ProcessRewards.execute()
                                            |
                                            v
                                    _handle_message(raw_json)
                                        |             |
                                        v             v
                              Transaction.from_dict   RewardsService.calculate()
                                                            |
                                                            v
                                                      RewardsResult (inmutable)
```

---

## Changes (Archivos Creados)

| Archivo | Rol |
|---|---|
| `src/application/ports/message_producer_port.py` | Puerto de salida (ABC) |
| `src/application/ports/message_consumer_port.py` | Puerto de entrada (ABC) |
| `src/application/use_cases/register_transaction.py` | Caso de uso productor |
| `src/application/use_cases/process_rewards.py` | Caso de uso consumidor |
| `tests/test_register_transaction.py` | 9 tests con mock del productor |
| `tests/test_process_rewards.py` | 11 tests con mock del consumidor |

---

## Resultados de Tests

```
46 passed in 0.93s

Name                                                Stmts   Miss  Cover
-----------------------------------------------------------------------
src\application\ports\message_consumer_port.py         5      0   100%
src\application\ports\message_producer_port.py         4      0   100%
src\application\use_cases\process_rewards.py          20      0   100%
src\application\use_cases\register_transaction.py     14      0   100%
src\domain\entities\transaction.py                    20      0   100%
src\domain\services\rewards_service.py                15      0   100%
TOTAL                                                 78      0   100%
```

---

## Strategic Decisions

| Decision | Justificacion |
|---|---|
| ABCs para puertos | Fuerza a los adaptadores a implementar el contrato; falla en tiempo de instanciacion si no lo hacen |
| Callback en `consume()` | Inversion de control: el caso de uso define QUE hacer, el adaptador define CUANDO llamarlo |
| `QUEUE_NAME` como constante | Un solo lugar para cambiar el nombre de la cola en toda la aplicacion |
| Mocks con `spec=` | `MagicMock(spec=Puerto)` garantiza que el mock solo expone metodos reales del contrato |
| `RewardsService` real en tests | Es logica pura sin efectos secundarios; no necesita mock, los tests son mas robustos |

---

## Next Steps

- Fase 4: Implementar `RabbitMQProducerAdapter` y `RabbitMQConsumerAdapter` (capa de infraestructura)
- Fase 4: Scripts de entrada `main_producer.py` y `main_consumer.py`
- Fase 5: Generar `coverage.xml` y ejecutar `sonar-scanner`
