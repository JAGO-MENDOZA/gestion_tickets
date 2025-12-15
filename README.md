# Sistema de Gestión de Tickets de Soporte

Sistema completo de gestión de tickets de soporte construido con Django, Django REST Framework, WebSockets, Celery y Redis. Incluye autenticación JWT, notificaciones en tiempo real, envío de correos asíncronos, control de acceso por roles, optimización de consultas y rate limiting.

## 🚀 Características

- **Autenticación JWT**: Sistema de autenticación seguro con tokens JWT
- **Roles y Permisos**: Sistema de roles (Customer y Agent) con control de acceso granular
- **CRUD de Tickets**: Gestión completa de tickets con filtros avanzados y búsqueda
- **Comentarios**: Sistema de comentarios asociados a tickets
- **Notificaciones en Tiempo Real**: WebSockets con Django Channels para notificaciones instantáneas
- **Correos Electrónicos**: Envío asíncrono de correos HTML con Celery
- **Cacheo**: Cacheo de APIs con Redis y invalidación automática
- **Rate Limiting**: Control de consultas por minuto por usuario/IP
- **Optimización de Consultas**: Uso de `select_related`, `prefetch_related` y `annotate` para evitar N+1
- **Generación de Data Falsa**: Script para generar datos de prueba (10,000+ tickets)
- **Documentación API**: Swagger/OpenAPI integrado

## 📋 Requisitos Previos

- Docker y Docker Compose
- Python 3.11+ (para desarrollo local sin Docker)

## 🛠️ Instalación y Ejecución

> ⚡ **¿Solo quieres levantar el proyecto rápido?** Lee [INICIO_RAPIDO.md](INICIO_RAPIDO.md)

### Opción 1: Docker Compose (Recomendado)

**Requisitos:**
- Docker Desktop instalado y corriendo
- Git (para clonar el repositorio)

**Pasos:**

1. **Clonar el repositorio:**
```bash
git clone <repository-url>
cd reto
```

2. **Levantar los servicios (TODO EN UNO):**
```bash
docker compose up --build
```

**¡Listo!** El proyecto se levantará automáticamente. No necesitas crear archivo `.env` (el proyecto funciona con valores por defecto).

Esto levantará automáticamente:
- **PostgreSQL** (puerto 5432) - Base de datos `ticket_support_db`
- **Redis** (puerto 6379) - Cache y broker para Celery
- **Django** (puerto 8000) - Aplicación web con Daphne
- **Celery Worker** - Procesador de tareas asíncronas
- **MailHog** - Servidor SMTP para desarrollo (puerto 8025 para UI, 1025 para SMTP)

4. **Ejecutar migraciones (si es la primera vez):**
```bash
docker compose exec web python manage.py migrate
```

5. **Crear superusuario:**
```bash
docker compose exec web python manage.py createsuperuser
```

6. **Generar datos de prueba (opcional):**
```bash
docker compose exec web python manage.py generate_fake_data --tickets 10000
```

**Nota:** Las migraciones se ejecutan automáticamente al levantar los servicios por primera vez.

### Opción 2: Desarrollo Local

1. **Crear entorno virtual:**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

2. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

3. **Configurar base de datos:**
   - Asegúrate de tener PostgreSQL y Redis corriendo
   - Crea una base de datos llamada `ticket_support`

4. **Configurar variables de entorno:**
```bash
cp .env.example .env
# Edita .env con tus configuraciones
```

5. **Ejecutar migraciones:**
```bash
python manage.py migrate
```

6. **Crear superusuario:**
```bash
python manage.py createsuperuser
```

7. **Ejecutar servidor:**
```bash
# Terminal 1: Django
daphne -b 0.0.0.0 -p 8000 config.asgi:application

# Terminal 2: Celery Worker
celery -A config.celery_app worker --loglevel=info
```

## 📚 Documentación de API

Una vez que el servidor esté corriendo, puedes acceder a la documentación interactiva:

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/
- **OpenAPI JSON**: http://localhost:8000/swagger.json

## 🔐 Autenticación

El sistema usa JWT (JSON Web Tokens) para autenticación.

### Registro de Usuario

```bash
POST /api/v1/auth/register/
Content-Type: application/json

{
  "username": "customer1",
  "email": "customer1@example.com",
  "password": "password123",
  "password_confirm": "password123",
  "first_name": "John",
  "last_name": "Doe",
  "role": "customer"
}
```

### Login

```bash
POST /api/v1/auth/login/
Content-Type: application/json

{
  "username": "customer1",
  "password": "password123"
}
```

Respuesta:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Usar Token

Incluye el token en las peticiones:
```bash
Authorization: Bearer <access_token>
```

## 🎫 Endpoints Principales

### Tickets

- `GET /api/v1/tickets/` - Listar tickets (con filtros y búsqueda)
- `POST /api/v1/tickets/` - Crear ticket
- `GET /api/v1/tickets/{id}/` - Detalle de ticket
- `PUT /api/v1/tickets/{id}/` - Actualizar ticket
- `PATCH /api/v1/tickets/{id}/` - Actualizar parcialmente ticket
- `POST /api/v1/tickets/{id}/assign/` - Asignar ticket a agente (solo agents)

**Filtros disponibles:**
- `?status=open` - Filtrar por estado
- `?priority=high` - Filtrar por prioridad
- `?assigned_to=1` - Filtrar por agente asignado
- `?search=texto` - Búsqueda en título y descripción
- `?ordering=-created_at` - Ordenar resultados

### Comentarios

- `GET /api/v1/tickets/comments/` - Listar comentarios
- `POST /api/v1/tickets/comments/` - Crear comentario
- `GET /api/v1/tickets/comments/{id}/` - Detalle de comentario
- `PUT /api/v1/tickets/comments/{id}/` - Actualizar comentario
- `DELETE /api/v1/tickets/comments/{id}/` - Eliminar comentario

**Filtros:**
- `?ticket=1` - Filtrar comentarios por ticket

### Notificaciones

- `GET /api/v1/notifications/emails/` - Listar logs de emails enviados

## 🔌 WebSockets

El sistema incluye notificaciones en tiempo real mediante WebSockets.

### Conexión WebSocket

Los WebSockets requieren autenticación JWT. Puedes pasar el token de dos formas:

**Opción 1: Token en query string (Recomendado)**
```javascript
const token = 'your_jwt_access_token';
const ws = new WebSocket(`ws://localhost:8000/ws/notifications/?token=${token}`);
```

**Opción 2: Token en headers (si el cliente lo soporta)**
```javascript
const token = 'your_jwt_access_token';
const ws = new WebSocket('ws://localhost:8000/ws/notifications/', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});
```

### Eventos Recibidos

**Ticket Creado:**
```json
{
  "type": "ticket_notification",
  "event": "ticket_created",
  "ticket_id": 1,
  "message": "A new ticket has been created"
}
```

**Estado de Ticket Cambiado:**
```json
{
  "type": "ticket_notification",
  "event": "ticket_status_changed",
  "ticket_id": 1,
  "message": "Ticket status has been updated"
}
```

**Comentario Agregado:**
```json
{
  "type": "comment_notification",
  "event": "comment_added",
  "ticket_id": 1,
  "comment_id": 5,
  "message": "A new comment has been added to ticket 'Ticket Title'"
}
```

### Ejemplo con JavaScript

```javascript
// Obtener token JWT primero (desde login)
const token = 'your_jwt_access_token_here';

// Conectar WebSocket con token en query string
const ws = new WebSocket(`ws://localhost:8000/ws/notifications/?token=${token}`);

ws.onopen = () => {
  console.log('WebSocket connected');
  // Enviar ping para mantener conexión
  ws.send(JSON.stringify({ type: 'ping' }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Notification received:', data);
  
  if (data.type === 'ticket_notification') {
    // Manejar notificación de ticket
    handleTicketNotification(data);
  } else if (data.type === 'comment_notification') {
    // Manejar notificación de comentario
    handleCommentNotification(data);
  } else if (data.type === 'pong') {
    // Respuesta a ping
    console.log('Pong received');
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('WebSocket disconnected');
};
```

## 📧 Correos Electrónicos

Los correos se envían de forma asíncrona usando Celery. Para desarrollo local, se usa MailHog que captura todos los emails.

- **MailHog UI**: http://localhost:8025
- **SMTP**: localhost:1025

Los correos se envían automáticamente cuando:
- Se crea un ticket
- Se cambia el estado de un ticket
- Se agrega un comentario a un ticket

Todos los correos enviados se registran en la base de datos (`EmailLog`).

## 🗄️ Generación de Datos Falsos

Para pruebas de rendimiento, puedes generar datos falsos usando el comando de gestión:

```bash
python manage.py generate_fake_data --tickets 10000 --comments-per-ticket 5
```

**Parámetros:**
- `--tickets`: Número de tickets a generar (default: 10000)
- `--comments-per-ticket`: Promedio de comentarios por ticket (default: 5)
- `--batch-size`: Tamaño de lote para operaciones bulk (default: 1000)

**Características:**
- Usa `bulk_create` para eficiencia
- Crea usuarios de prueba automáticamente si no existen
- Genera datos realistas con fechas distribuidas
- Optimizado para generar grandes volúmenes rápidamente

**Ejemplo de uso:**
```bash
# Generar 10,000 tickets con ~5 comentarios cada uno
docker compose exec web python manage.py generate_fake_data --tickets 10000

# Generar 50,000 tickets con ~10 comentarios cada uno
docker compose exec web python manage.py generate_fake_data --tickets 50000 --comments-per-ticket 10
```

## ⚡ Optimizaciones Implementadas

### Consultas Optimizadas

1. **select_related**: Para relaciones ForeignKey (evita N+1)
   ```python
   Ticket.objects.select_related('created_by', 'assigned_to')
   ```

2. **prefetch_related**: Para relaciones reversas (ManyToMany, reverse ForeignKey)
   ```python
   Ticket.objects.prefetch_related('comments__created_by')
   ```

3. **annotate**: Para agregaciones sin consultas adicionales
   ```python
   Ticket.objects.annotate(
       comment_count=Count('comments'),
       last_comment_date=Max('comments__created_at')
   )
   ```

4. **Índices de Base de Datos**: Índices en campos frecuentemente consultados

### Cacheo

- Cacheo de listados de tickets (TTL: 5 minutos)
- Cacheo de detalles de tickets (TTL: 5 minutos)
- Invalidación automática al crear/actualizar tickets o comentarios

### Rate Limiting

- **GET requests**: 100/min por usuario, 200/min por IP
- **POST requests**: 20/min por usuario
- **PUT/PATCH requests**: 30/min por usuario
- **Login**: 10/min por IP
- **Register**: 5/min por IP

## 🏗️ Arquitectura

```
ticket_support/
├── config/              # Configuración del proyecto
│   ├── settings/        # Configuraciones (base, local, production)
│   ├── urls.py         # URLs principales
│   ├── asgi.py         # Configuración ASGI para Channels
│   └── celery_app.py    # Configuración Celery
├── ticket_support/
│   ├── users/          # App de usuarios y autenticación
│   ├── tickets/         # App de tickets y comentarios
│   └── notifications/  # App de notificaciones WebSocket
└── requirements/        # Dependencias Python
```

## 🔒 Roles y Permisos

### Customer (Cliente)
- Puede crear tickets
- Puede ver y editar solo sus propios tickets
- Puede comentar en sus tickets
- Recibe notificaciones de sus tickets

### Agent (Agente)
- Puede ver todos los tickets
- Puede editar cualquier ticket
- Puede cambiar estados de tickets
- Puede asignar tickets
- Puede comentar en cualquier ticket
- Recibe notificaciones de todos los tickets

## 🧪 Testing

Para ejecutar tests (cuando estén implementados):

```bash
pytest
```

## 📝 Variables de Entorno

Principales variables de entorno (ver `.env.example`):

- `DJANGO_SECRET_KEY`: Clave secreta de Django
- `DJANGO_DEBUG`: Modo debug (True/False)
- `DATABASE_URL`: URL de conexión a PostgreSQL
- `REDIS_URL`: URL de conexión a Redis
- `CELERY_BROKER_URL`: URL del broker de Celery
- `CELERY_RESULT_BACKEND`: URL del backend de resultados de Celery
- `EMAIL_HOST`: Host SMTP
- `EMAIL_PORT`: Puerto SMTP
- `DEFAULT_FROM_EMAIL`: Email remitente por defecto

## 🚀 Despliegue en Producción

Para instrucciones detalladas de despliegue, consulta el archivo [DEPLOY.md](DEPLOY.md).

### Resumen Rápido:

1. **Obtener servicios externos**:
   - Base de datos PostgreSQL (Railway, Supabase, Neon, etc.)
   - Redis (Railway, Upstash, Redis Cloud, etc.)
   - Servicio SMTP (SendGrid, Mailgun, etc.)

2. **Configurar variables de entorno**:
   - Ver `.env.production.example` para referencia
   - Configurar `DATABASE_URL` con tu conexión PostgreSQL
   - Configurar `REDIS_URL` con tu conexión Redis
   - Configurar credenciales SMTP

3. **Desplegar**:
   - Opciones: Railway, Render, Heroku, DigitalOcean
   - Ver `DEPLOY.md` para instrucciones específicas

4. **Post-despliegue**:
   - Ejecutar migraciones: `python manage.py migrate`
   - Crear superusuario: `python manage.py createsuperuser`
   - Verificar que Celery Worker esté corriendo

## 📊 Decisiones Técnicas

### ¿Por qué Django Channels?
- Soporte nativo para WebSockets
- Integración perfecta con Django
- Escalable con Redis como backend

### ¿Por qué Celery?
- Tareas asíncronas para emails
- No bloquea el request/response
- Escalable con múltiples workers

### ¿Por qué Redis?
- Cache de alta velocidad
- Broker para Celery
- Channel layer para WebSockets
- Todo en una sola tecnología

### ¿Por qué JWT?
- Stateless authentication
- Escalable
- Estándar de la industria
- Funciona bien con APIs REST

## 🐛 Troubleshooting

### Error: "Connection refused" al conectar a PostgreSQL
- Verifica que PostgreSQL esté corriendo
- Verifica las credenciales en `.env`

### Error: "Redis connection failed"
- Verifica que Redis esté corriendo
- Verifica la URL en `.env`

### WebSockets no funcionan
- Verifica que Daphne esté corriendo (no el servidor de desarrollo de Django)
- Verifica que Redis esté disponible para Channels
- Verifica que el token JWT sea válido

### Emails no se envían
- Verifica que Celery Worker esté corriendo
- Verifica la configuración SMTP
- En desarrollo, verifica MailHog en http://localhost:8025

## 📄 Licencia

Este proyecto es parte de un reto técnico.

## 👤 Autor

Desarrollado como parte de un reto técnico.

---

**Nota**: Este sistema está diseñado para demostrar habilidades en desarrollo backend con Django, incluyendo optimizaciones de performance, arquitectura escalable y buenas prácticas.

