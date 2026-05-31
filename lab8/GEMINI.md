# Laboratorio 8: Arquitectura de Software y Calidad de Código

## Project Overview
Este proyecto es parte del Laboratorio 8 de la carrera de Ingeniería de Software. El objetivo principal es diseñar e implementar una solución de software que aplique principios de buen diseño (modularidad, abstracción, bajo acoplamiento y alta cohesión) utilizando mensajería y procesamiento de eventos.

El proyecto incluye ejemplos de integración con:
- **RabbitMQ**: Utilizando la librería `pika`.
- **Apache Kafka**: Utilizando la librería `confluent_kafka`.
- **SonarQube**: Para análisis de calidad de código y cobertura de pruebas.

## Project Structure
- `gt_files/`: Contiene los archivos base, ejemplos de productores/consumidores y documentos de instrucciones.
  - `producer-rabbit.py` & `consumer-rabbit.py`: Ejemplos de implementación con RabbitMQ.
  - `producer-kafka.py` & `consumer-kafka.py`: Ejemplos de implementación con Kafka.
  - `indicaciones_profesor.txt`: Instrucciones detalladas y credenciales de acceso.
  - `sonar-project.properties`: Configuración para el escaneo de SonarQube.
- `AGENTS/`: Directorio destinado para agentes (actualmente vacío).
- `REPORTES/`: Directorio para informes y resultados (actualmente vacío).

## Getting Started

### Prerequisites
- Python 3.x
- Librerías necesarias:
  ```bash
  pip install pika confluent-kafka
  ```
- Sonar Scanner instalado localmente.

### Running the Examples

#### RabbitMQ
1. Inicia el consumidor:
   ```bash
   python gt_files/consumer-rabbit.py
   ```
2. En otra terminal, envía un mensaje con el productor:
   ```bash
   python gt_files/producer-rabbit.py
   ```

#### Kafka
1. En Kafka, el productor suele ejecutarse primero para crear el topic si no existe:
   ```bash
   python gt_files/producer-kafka.py
   ```
2. Inicia el consumidor para recibir los mensajes:
   ```bash
   python gt_files/consumer-kafka.py
   ```

### Quality Analysis with SonarQube
Para ejecutar el análisis de código:
1. Asegúrate de actualizar `sonar.projectKey` en `gt_files/sonar-project.properties` con tu `nombre_apellido_t1`.
2. Ejecuta el comando desde la raíz:
   ```bash
   sonar-scanner -Dproject.settings=gt_files/sonar-project.properties
   ```

## Development Conventions
- **Modularidad**: Separar la lógica de mensajería de la lógica de negocio.
- **Calidad**: Mantener una alta cobertura de pruebas (reportada en `coverage.xml`).
- **Nombramiento**: Seguir las convenciones de `PEP 8` para código Python.
- **SonarQube**: Todos los entregables deben pasar el análisis de SonarQube según las reglas establecidas por el profesor.

## Credentials
*Nota: Estas credenciales son para fines académicos según `indicaciones_profesor.txt`.*
- **RabbitMQ**: `user: students`, `pass: Ut3c2026`
- **SonarQube**: `user: students`, `pass: Ut3c2026GG++`
