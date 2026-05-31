# Checkpoint 4 - Adaptadores RabbitMQ e Infraestructura

**Status:** Success
**Fecha:** 2026-05-30

---

## Logica Implementada

Para lograr **conectar la logica de negocio con RabbitMQ sin contaminar el dominio**, se
implementaron los dos adaptadores en `src/infrastructure/rabbitmq/`. Estos son los UNICOS
archivos del proyecto que importan `pika`.

`RabbitMQProducerAdapter` implementa `MessageProducerPort`. Cuando `RegisterTransaction`
llama a `producer.publish(queue, message)`, el adaptador abre una `BlockingConnection`
hacia el broker, declara la cola como `durable=True` (sobrevive reinicios del broker),
publica el mensaje con `delivery_mode=2` (persistente en disco) y cierra la conexion en
el `finally` — sin importar si hubo error. Los errores de `pika` se traducen a
`ConnectionError` o `RuntimeError` para que la capa de aplicacion no necesite conocer
las excepciones de `pika`.

`RabbitMQConsumerAdapter` implementa `MessageConsumerPort`. Cuando `ProcessRewards`
llama a `consumer.consume(queue, callback)`, el adaptador abre una conexion persistente,
configura `prefetch_count=1` (procesa un mensaje a la vez, evita saturar), y registra
un closure interno `_on_message` como handler de pika. Ese closure decodifica el body
de bytes a string y llama al callback del caso de uso. Si el callback tiene exito: `ack`.
Si lanza excepcion: `nack` con `requeue=False` (el mensaje va a la dead-letter queue,
no bloquea la cola). `KeyboardInterrupt` se captura para salir limpiamente.

Los entry points `main_producer.py` y `main_consumer.py` hacen el ensamblaje final
(composition root): instancian el adaptador, el caso de uso, y los conectan.

---

## Flujo Completo End-to-End

```
main_producer.py
    |
    +--> RabbitMQProducerAdapter(host, port, user, pass)   [infraestructura]
    +--> RegisterTransaction(producer)                      [aplicacion]
    +--> use_case.execute(Transaction(...))
              |
              v
         transaction.to_dict() --> JSON
              |
              v
         producer.publish(queue, json_str)
              |
              v
         pika.BlockingConnection --> RabbitMQ (213.199.42.57:5672)
              |
              v
         cola: "restaurant_transactions"

main_consumer.py
    |
    +--> RabbitMQConsumerAdapter(host, port, user, pass)   [infraestructura]
    +--> RewardsService()                                   [dominio]
    +--> ProcessRewards(consumer, rewards_service)          [aplicacion]
    +--> use_case.execute()
              |
              v
         consumer.consume(queue, _handle_message)
              |
              v
         pika escucha cola "restaurant_transactions"
              |
        [mensaje llega]
              |
              v
         _handle_message(raw_json)
              |
              v
         Transaction.from_dict(json) --> RewardsService.calculate()
              |
              v
         RewardsResult(puntos=X, cashback=Y) -- logeado
```

---

## Changes (Archivos Creados)

| Archivo | Rol |
|---|---|
| `src/infrastructure/rabbitmq/rabbit_producer.py` | Adaptador productor RabbitMQ |
| `src/infrastructure/rabbitmq/rabbit_consumer.py` | Adaptador consumidor RabbitMQ |
| `main_producer.py` | Entry point del sistema restaurante |
| `main_consumer.py` | Entry point del microservicio de recompensas |
| `tests/test_rabbitmq_adapters.py` | 18 tests con patch de pika |

---

## Resultados de Tests

```
64 passed in 0.87s

Name                                                Stmts   Miss  Cover
-----------------------------------------------------------------------
src\infrastructure\rabbitmq\rabbit_consumer.py        44      2    95%
src\infrastructure\rabbitmq\rabbit_producer.py        30      2    93%
TOTAL                                                152      4    97%
```

Las 4 lineas sin cubrir corresponden al handler de `AMQPChannelError`, un caso de
error de bajo nivel del broker que requeriria un entorno RabbitMQ real para simularse.
La cobertura del 97% supera ampliamente el minimo del 85%.

---

## Strategic Decisions

| Decision | Justificacion |
|---|---|
| `durable=True` en colas | Las colas sobreviven reinicios del broker |
| `delivery_mode=2` | Mensajes persistentes en disco, no se pierden si el broker cae |
| `prefetch_count=1` | El consumidor procesa un mensaje a la vez, evita sobrecarga |
| `nack(requeue=False)` | Mensajes invalidos van a dead-letter, no bloquean la cola |
| `connection_attempts=3` | Reintentos automaticos ante caidas transitorias del broker |
| `finally: connection.close()` | Garantia de limpieza de recursos en cualquier escenario |
| `patch("pika.BlockingConnection")` | Tests sin red real, rapidos y deterministas |

---

## Next Steps

- Fase 5: Generar `coverage.xml` y ejecutar `sonar-scanner`
- Fase 6: Verificar Quality Gate en SonarQube (`https://sonarqube.ingsoftware.lat/`)
- Fase 7: Reporte final de arquitectura y resultados
