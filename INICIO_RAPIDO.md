# 🚀 Inicio Rápido - Levantar el Proyecto con Docker

Esta guía te permitirá levantar el proyecto en **menos de 5 minutos**.

## ✅ Requisitos Previos

Solo necesitas tener instalado:
- **Docker Desktop** (incluye Docker y Docker Compose)
  - Descarga: https://www.docker.com/products/docker-desktop/
  - Verifica instalación: `docker --version` y `docker compose version`

## 📦 Pasos para Levantar el Proyecto

### 1. Clonar el Repositorio

```bash
git clone <URL-DEL-REPOSITORIO>
cd reto
```

### 2. Levantar los Servicios (TODO EN UNO)

```bash
docker compose up --build
```

**¡Eso es todo!** Este comando:
- ✅ Descarga todas las imágenes necesarias
- ✅ Construye la imagen de Django
- ✅ Crea la base de datos PostgreSQL
- ✅ Ejecuta las migraciones automáticamente
- ✅ Levanta todos los servicios

### 3. Esperar a que Todo Esté Listo

Verás mensajes como:
```
web-1     | Operations to perform:
web-1     |   Apply all migrations: ...
web-1     | Running migrations:
web-1     |   Applying ... OK
web-1     | Starting server at http://0.0.0.0:8000
```

Cuando veas `Starting server at http://0.0.0.0:8000`, el proyecto está listo.

### 4. Crear un Usuario Administrador (Opcional)

En una **nueva terminal**, ejecuta:

```bash
docker compose exec web python manage.py createsuperuser
```

Sigue las instrucciones para crear tu usuario admin.

### 5. Acceder al Proyecto

- **API Django Admin:** http://localhost:8000/admin/
- **API Swagger (Documentación):** http://localhost:8000/swagger/
- **API ReDoc (Documentación):** http://localhost:8000/redoc/
- **MailHog (Emails):** http://localhost:8025/

## 🛑 Detener el Proyecto

```bash
# Detener servicios (mantiene datos)
docker compose stop

# Detener y eliminar contenedores (mantiene datos)
docker compose down

# Detener y eliminar TODO (incluyendo base de datos)
docker compose down -v
```

## 🔧 Comandos Útiles

```bash
# Ver logs en tiempo real
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f web

# Ejecutar comandos Django
docker compose exec web python manage.py <comando>

# Acceder a la shell de Django
docker compose exec web python manage.py shell

# Generar datos de prueba (10,000 tickets)
docker compose exec web python manage.py generate_fake_data --tickets 10000
```

## ❓ Problemas Comunes

### Puerto 8000 ya está en uso
```bash
# Opción 1: Cambiar puerto en docker-compose.yml
# Cambia "8000:8000" por "8001:8000"

# Opción 2: Detener lo que usa el puerto
lsof -ti:8000 | xargs kill -9  # macOS/Linux
```

### Error: "Cannot connect to Docker daemon"
- Asegúrate de que **Docker Desktop esté corriendo**
- En macOS/Windows, abre Docker Desktop desde aplicaciones

### Error: "relation does not exist"
```bash
# Forzar recreación de la base de datos
docker compose down -v
docker compose up --build
```

## 📝 Notas Importantes

- **No necesitas crear archivo `.env`**: El proyecto funciona con valores por defecto
- **No necesitas instalar Python o PostgreSQL**: Todo corre en Docker
- **Los datos persisten**: La base de datos se guarda en un volumen de Docker
- **Primera vez puede tardar**: La descarga de imágenes puede tomar unos minutos

## 🎯 ¿Listo?

Una vez levantado, puedes:
1. Acceder al admin: http://localhost:8000/admin/
2. Ver la documentación API: http://localhost:8000/swagger/
3. Probar los endpoints desde Postman o cualquier cliente HTTP

---

**¿Necesitas ayuda?** Revisa el [README.md](README.md) completo para más detalles.

