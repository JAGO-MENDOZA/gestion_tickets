# Versiones del Proyecto

## Versiones Principales

### Python
- **Versión:** 3.11.14
- **Imagen Docker:** `python:3.11-slim`
- **Ubicación:** `Dockerfile` línea 1

### Django
- **Versión:** 4.2.7
- **Ubicación:** `requirements/base.txt` línea 2

### Django REST Framework
- **Versión:** 3.14.0
- **Ubicación:** `requirements/base.txt` línea 3

## Otras Dependencias Principales

### Base de Datos
- **PostgreSQL:** 15 (imagen Docker)
- **psycopg2-binary:** 2.9.9

### Autenticación
- **djangorestframework-simplejwt:** 5.3.0
- **PyJWT:** 2.8.0

### WebSockets
- **channels:** 4.0.0
- **channels-redis:** 4.1.0
- **daphne:** 4.0.0

### Tareas Asíncronas
- **celery:** 5.3.4
- **redis:** 5.0.1
- **django-redis:** 5.2.0
- **hiredis:** 2.2.3

### Documentación API
- **drf-yasg:** 1.21.7

### Rate Limiting
- **django-ratelimit:** 4.1.0

### Email
- **django-anymail:** 10.2

## Servicios Docker

- **PostgreSQL:** postgres:15
- **Redis:** redis:7-alpine
- **MailHog:** mailhog/mailhog:latest

## Notas

- Todas las versiones están fijadas (pinned) en `requirements/base.txt`
- Para desarrollo local, se instalan dependencias adicionales desde `requirements/local.txt`
- Para producción, se instalan dependencias desde `requirements/production.txt`
