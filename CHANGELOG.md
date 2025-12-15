# Changelog

## [1.0.0] - 2024-01-XX

### Added
- Sistema completo de gestión de tickets de soporte
- Autenticación JWT con roles (Customer, Agent)
- CRUD completo de tickets y comentarios
- Notificaciones en tiempo real con WebSockets (Django Channels)
- Envío asíncrono de correos HTML con Celery
- Cacheo de APIs con Redis e invalidación automática
- Rate limiting por usuario/IP
- Optimización de consultas (select_related, prefetch_related, annotate)
- Script de generación de datos falsos para pruebas de rendimiento
- Documentación API con Swagger/OpenAPI
- Dockerización completa con Docker Compose
- Integración con MailHog para desarrollo local

### Technical Details
- Django 4.2.7
- Django REST Framework 3.14.0
- Django Channels 4.0.0
- Celery 5.3.4
- PostgreSQL 15
- Redis 7
- Daphne como servidor ASGI

