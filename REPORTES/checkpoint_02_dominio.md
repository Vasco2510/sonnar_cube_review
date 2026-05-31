# Checkpoint 2 - Capa de Dominio

**Status:** Success
**Fecha:** 2026-05-30

---

## Logica Implementada

Para lograr **representar y validar una transaccion de consumo**, se implemento `transaction.py` en
`src/domain/entities/`, el cual expone la clase `Transaction` (dataclass con validacion en
`__post_init__`). Esta entidad es auto-contenida: no importa nada de infraestructura ni mensajeria.

Para lograr **calcular recompensas**, `rewards_service.py` en `src/domain/services/` importa
`Transaction` y expone `RewardsService.calculate()`, que retorna un `RewardsResult` (frozen
dataclass — inmutable por diseno). Ningun otro modulo del sistema tiene razon de tocar estas reglas
de negocio: son el nucleo protegido.

Los tests en `tests/test_transaction.py` y `tests/test_rewards_service.py` verifican creacion
valida, validaciones de negocio, serializacion round-trip e inmutabilidad.

---

## Flujo de Dependencias

```
tests/test_transaction.py       --> src/domain/entities/transaction.py
tests/test_rewards_service.py   --> src/domain/services/rewards_service.py
                                        --> src/domain/entities/transaction.py
```

`RewardsService` consume `Transaction`, y `Transaction` no depende de nadie mas.

---

## Changes (Archivos Modificados)

| Archivo | Accion |
|---|---|
| `src/domain/entities/transaction.py` | Creado |
| `src/domain/services/rewards_service.py` | Creado |
| `tests/test_transaction.py` | Creado |
| `tests/test_rewards_service.py` | Creado |
| `AGENTS/plan.md` | Actualizado (regla de comunicacion) |

---

## Resultados de Tests

```
26 passed in 0.26s

Name                                     Stmts   Miss  Cover
------------------------------------------------------------
src\domain\entities\transaction.py          20      0   100%
src\domain\services\rewards_service.py      15      0   100%
TOTAL                                       35      0   100%
```

---

## Strategic Decisions

| Decision | Justificacion |
|---|---|
| `dataclass` para Transaction | Reduce boilerplate, genera `__eq__` y `__repr__` automaticamente |
| Validacion en `__post_init__` | Las reglas de negocio viven en el dominio, no en la capa de aplicacion |
| `frozen=True` en RewardsResult | El resultado de un calculo no debe ser mutable |
| `to_dict` / `from_dict` en Transaction | Permite serializacion JSON sin acoplar al broker |
| Constantes `POINTS_RATE` / `CASHBACK_RATE` | Facilita cambiar tasas sin tocar logica |

---

## Next Steps

- Fase 3: Implementar puertos (ABCs) `MessageProducerPort` y `MessageConsumerPort`
- Fase 3: Implementar casos de uso `RegisterTransaction` y `ProcessRewards`
- Fase 3: Tests con mocks para los casos de uso
