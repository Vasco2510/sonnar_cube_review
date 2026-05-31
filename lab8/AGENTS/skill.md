# AI Agent Skill: Laboratorio 8 - Event-Driven Architecture

## Objectives
Implementar el Sistema de Recompensas de Restaurantes siguiendo principios de Arquitectura Hexagonal y garantizando calidad mediante SonarQube y pruebas unitarias.

## Strategy & Roadmap (Checkpoints)

### Phase 1: Research & Setup
- [ ] Validar conexión con RabbitMQ utilizando las credenciales de `indicaciones_profesor.txt`.
- [ ] Validar conexión con Apache Kafka utilizando las credenciales de `indicaciones_profesor.txt`.
- [ ] Inicializar repositorio con estructura de Arquitectura Hexagonal (`src/domain`, `src/application`, `src/infrastructure`).
- [ ] Configurar entorno virtual y dependencias (`pika`, `confluent-kafka`, `pytest`, `pytest-cov`).

### Phase 2: Domain & Application Layer
- [ ] Definir entidad `Transaction` en el dominio (monto, tarjeta, restaurante, timestamp).
- [ ] Implementar lógica de cálculo de recompensas (puntos/cashback) en `domain/services`.
- [ ] Crear puerto `MessageProducerPort` y `MessageConsumerPort` (abstracciones).
- [ ] Implementar caso de uso `RegisterTransaction` (Productor).
- [ ] Implementar caso de uso `ProcessRewards` (Consumidor).

### Phase 3: Infrastructure Layer (Adapters)
- [ ] Implementar `RabbitMQProducerAdapter` y `RabbitMQConsumerAdapter`.
- [ ] Implementar `KafkaProducerAdapter` y `KafkaConsumerAdapter`.
- [ ] Asegurar que los adaptadores manejen errores de conexión de forma proactiva.

### Phase 4: Testing & Quality
- [ ] Lograr >85% de cobertura en lógica de dominio y aplicación.
- [ ] Crear mocks para los brokers de mensajería para pruebas de integración.
- [ ] Configurar `sonar-project.properties` con los valores correctos (projectKey personalizado).
- [ ] Ejecutar `sonar-scanner` y verificar que pase el Quality Gate.

### Phase 5: Reporting
- [ ] Generar reporte inicial de arquitectura en `REPORTES/architecture.md`.
- [ ] Generar reporte de ejecución y resultados de pruebas en `REPORTES/test_results.md`.
- [ ] Generar reporte final de calidad de SonarQube en `REPORTES/sonarqube_report.md`.

## Master Plan for AI Agent
1. **Analizar Contexto:** Leer `gt_files/enunciado.md` y `gt_files/indicaciones_profesor.txt`.
2. **Implementación Incremental:** Empezar por el dominio, luego los puertos, y finalmente los adaptadores.
3. **Validación Continua:** Por cada cambio en el dominio, correr tests unitarios.
4. **Reporte Proactivo:** Por cada fase completada, generar un archivo en `REPORTES/` detallando cambios y decisiones estratégicas.

## Variables & Credentials
- **Server:** `213.199.42.57`
- **RabbitMQ:**
  - User: `students`
  - Pass: `Ut3c2026`
  - Port: `5672`
  - VHost: `/`
- **Kafka:**
  - Server: `213.199.42.57`
  - Port: `9092` (Verificar si `5672` es solo para Rabbit o compartido)
- **SonarQube:**
  - URL: `https://sonarqube.ingsoftware.lat/`
  - User: `students`
  - Pass: `Ut3c2026GG++`
  - Token: `sqa_4e296de25b56b315988b9a9dfd137d2b4f97e7c3`

## Reporting Instructions
- Cada reporte en `REPORTES/` debe incluir:
  - **Status:** (Success/Failure)
  - **Changes:** Lista de archivos modificados.
  - **Strategic Decisions:** Justificación de por qué se eligió cierta implementación.
  - **Next Steps:** Qué sigue en el plan.
