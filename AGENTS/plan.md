# Plan Maestro: Laboratorio 8 - Sistema de Recompensas de Restaurantes

## Contexto
Implementar un sistema de recompensas Event-Driven usando **Arquitectura Hexagonal** en Python,
con mensajeria via **RabbitMQ**, cobertura de pruebas >85%, y analisis de calidad via SonarQube.

## Credenciales (RabbitMQ)
- **Server:** `213.199.42.57`
- **Port:** `5672`
- **User:** `students`
- **Password:** `Ut3c2026`
- **VHost:** `/`

## Credenciales (SonarQube)
- **URL:** `https://sonarqube.ingsoftware.lat/`
- **User:** `students`
- **Password:** `Ut3c2026GG++`
- **Token:** `sqa_4e296de25b56b315988b9a9dfd137d2b4f97e7c3`
- **projectKey:** `yuri_escobar_t1`

---

## Estructura de Archivos

```
lab_sonnar/
├── src/
│   ├── __init__.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   └── transaction.py        # Entidad Transaction (dataclass)
│   │   └── services/
│   │       ├── __init__.py
│   │       └── rewards_service.py    # Logica de calculo de puntos/cashback
│   ├── application/
│   │   ├── __init__.py
│   │   ├── ports/
│   │   │   ├── __init__.py
│   │   │   ├── message_producer_port.py   # ABC: interfaz del productor
│   │   │   └── message_consumer_port.py   # ABC: interfaz del consumidor
│   │   └── use_cases/
│   │       ├── __init__.py
│   │       ├── register_transaction.py    # Caso de uso: publicar evento
│   │       └── process_rewards.py         # Caso de uso: procesar recompensas
│   └── infrastructure/
│       ├── __init__.py
│       └── rabbitmq/
│           ├── __init__.py
│           ├── rabbit_producer.py         # Adaptador productor RabbitMQ
│           └── rabbit_consumer.py         # Adaptador consumidor RabbitMQ
├── tests/
│   ├── __init__.py
│   ├── test_transaction.py
│   ├── test_rewards_service.py
│   ├── test_register_transaction.py
│   └── test_process_rewards.py
├── sonar-project.properties
├── requirements.txt
├── .gitignore
└── REPORTES/
    ├── architecture.md
    ├── test_results.md
    └── sonarqube_report.md
```

---

## Fases de Ejecucion

### Fase 1: Setup (CHECKPOINT 1)
- [x] Crear `AGENTS/plan.md`
- [ ] Crear estructura de carpetas `src/` y `tests/` con `__init__.py`
- [ ] Crear `requirements.txt`
- [ ] Crear `sonar-project.properties` en raiz
- [ ] Crear `.gitignore`
- [ ] Instalar dependencias en `.venv`
- [ ] Verificar que `pytest` corre sin errores

### Fase 2: Capa de Dominio (CHECKPOINT 2)
- [ ] Implementar `Transaction` (dataclass: amount, card_number, restaurant_code, timestamp)
- [ ] Implementar `RewardsService` (puntos = amount * 0.1, cashback = amount * 0.05)
- [ ] Tests unitarios para entidad y servicio
- [ ] Cobertura parcial verificada

### Fase 3: Puertos y Casos de Uso (CHECKPOINT 3)
- [ ] Implementar `MessageProducerPort` (ABC)
- [ ] Implementar `MessageConsumerPort` (ABC)
- [ ] Implementar `RegisterTransaction` (serializa y delega al productor)
- [ ] Implementar `ProcessRewards` (deserializa, calcula recompensas)
- [ ] Tests con mocks para los casos de uso

### Fase 4: Adaptadores RabbitMQ (CHECKPOINT 4)
- [ ] Implementar `RabbitMQProducerAdapter`
- [ ] Implementar `RabbitMQConsumerAdapter`
- [ ] Manejar errores de conexion proactivamente
- [ ] Scripts de entrada: `main_producer.py` y `main_consumer.py`

### Fase 5: Calidad y Cobertura (CHECKPOINT 5)
- [ ] Cobertura >85% en `src/domain` y `src/application`
- [ ] Generar `coverage.xml`
- [ ] Ejecutar `sonar-scanner`
- [ ] Verificar Quality Gate en SonarQube

### Fase 6: Reportes (CHECKPOINT 6)
- [ ] `REPORTES/architecture.md`
- [ ] `REPORTES/test_results.md`
- [ ] `REPORTES/sonarqube_report.md`

---

## Decisiones Arquitectonicas

| Decision | Eleccion | Justificacion |
|---|---|---|
| Broker | RabbitMQ | Credenciales del profesor, ejemplos provistos |
| Arquitectura | Hexagonal | Indicado en enunciado, separa dominio de infraestructura |
| Serializacion | JSON | Simple, legible, estandar para mensajeria |
| Calculo puntos | amount * 0.1 | Regla de negocio simple y demostrable |
| Test framework | pytest + pytest-cov | Estandar de la industria en Python |
| Mocks | unittest.mock | Sin dependencias externas adicionales |

---

## Reglas de Calidad
- PEP 8 en todo el codigo
- Docstrings en clases y metodos publicos
- Sin credenciales hardcodeadas en logica de negocio (usar variables de entorno o config)
- Sin codigo duplicado entre adaptadores
- Cada modulo con responsabilidad unica (SRP)

## Regla de Comunicacion (Explicacion por Entrega)
Antes de cada checkpoint, el agente debe explicar la logica implementada siguiendo este patron:

> "Para lograr **[proposito/objetivo]**, primero se implemento **[modulo A]**, el cual expone **[interfaz/metodo]**.
> Este es consumido por **[modulo B]**, que a su vez llama a **[modulo C]** para **[razon]**.
> El punto de entrada es **[archivo]**, y el resultado final es **[output observable]**."

Esto aplica a cada capa: dominio, aplicacion, infraestructura y tests.
