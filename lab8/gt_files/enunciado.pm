# Enunciado: Laboratorio 8 - Sistema de Recompensas de Restaurantes

## 1. Objetivo Principal
Diseñar e implementar una solución de software modular para un programa de recompensas y lealtad utilizando mensajería y procesamiento de eventos (Event-Driven Architecture - EDA). La solución debe evidenciar principios de buen diseño: modularidad, abstracción, bajo acoplamiento y alta cohesión.

## 2. Requerimientos Técnicos
- **Lenguaje:** Python.
- **Plataformas de Mensajería:** RabbitMQ o Apache Kafka.
- **Calidad de Código:** SonarQube con cobertura de pruebas mínima del 85%.
- **Infraestructura:**
  - **Servidor:** 213.199.42.57
  - **RabbitMQ:** User 'students', Password 'Ut3c2026', Port 5672, VHost '/'.
  - **Kafka:** Server 213.199.42.57, Port 9092 (o 5672 según indicaciones).
  - **SonarQube:** User 'students', Password 'Ut3c2026GG++', URL: `https://sonarqube.ingsoftware.lat/`.

## 3. Funcionalidades del Sistema

### Productor (Sistema del Restaurante)
Debe publicar un mensaje/evento cada vez que se realiza un consumo. El mensaje debe contener:
- Monto consumido.
- Número de tarjeta del cliente.
- Código del restaurante afiliado.
- Timestamp de la transacción.

### Consumidor (Microservicio de Recompensas)
Debe recibir los mensajes y realizar:
- Cálculo de puntos o cashback acumulado.
- Actualización de la cuenta de recompensas del cliente.

### (Opcional) Segundo Evento
Publicar un evento de notificación (Email/SMS) tras la actualización exitosa de los puntos.

## 4. Requerimientos de Calidad (SonarQube)
- **Cobertura de Pruebas:** >85%.
- **Métricas:** Cumplir estándares de Confiabilidad, Seguridad y Mantenibilidad.
- **Duplicación:** Mantener bajos niveles de código duplicado.

## 5. Requerimientos Arquitectónicos
- Aplicar patrones como: Hexagonal Architecture, Clean Architecture o Microservicios.
- Entregable: Diagrama de Casos de Uso y breve documento arquitectónico.
