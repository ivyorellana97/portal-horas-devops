# portal-horas-devops

Portal de disponibilidad de horas médicas para una red de centros de atención ambulatoria, desarrollado como proyecto integrador de la asignatura DevOps (IACC).

> **Aviso:** todos los datos del proyecto (especialidades, centros y horarios) son **ficticios**. El repositorio no contiene nombres reales, RUT, datos clínicos ni credenciales.

## Arquitectura

```
Navegador ──► frontend (Nginx, puerto 8080) ──► /api/ ──► api (Flask + Gunicorn, puerto 5000 interno)
                        └──────────── red interna portal-net ────────────┘
```

| Servicio   | Imagen                         | Función                                                                 |
|------------|--------------------------------|-------------------------------------------------------------------------|
| `frontend` | `portal-horas-frontend:1.0.0`  | Entrega la página web y reenvía las solicitudes `/api/` a la API.       |
| `api`      | `portal-horas-api:1.0.0`       | Responde `/api/health` y `/api/appointments` en formato JSON.           |

La API no publica puertos hacia el equipo: solo es accesible a través del proxy de Nginx.

## Estructura del repositorio

```
.
├── .github/workflows/devops-pipeline.yml   # Pipeline de CI con GitHub Actions
├── api/
│   ├── app.py                              # API Flask
│   ├── requirements.txt                    # Dependencias con versión fija
│   ├── requirements-dev.txt                # Dependencias de pruebas
│   ├── pytest.ini
│   ├── tests/test_app.py                   # Pruebas automatizadas
│   └── Dockerfile
├── frontend/
│   ├── src/ (index.html, styles.css, app.js)
│   ├── nginx.conf                          # Servidor web y proxy /api/
│   └── Dockerfile
├── evidence/                               # Evidencias del proyecto
├── compose.yaml                            # Orquestación de los servicios
├── .env.example                            # Variables de entorno de ejemplo (no sensibles)
└── .gitignore
```

## Requisitos

- Docker Desktop con Docker Compose v2
- Git
- Puerto `8080` libre (se puede cambiar con la variable `FRONTEND_PORT`)

## Cómo ejecutar el proyecto

```bash
git clone https://github.com/ivyorellana97/portal-horas-devops.git
cd portal-horas-devops

# 1. Crear el archivo de variables a partir de la plantilla (opcional)
cp .env.example .env

# 2. Validar la configuración
docker compose config

# 3. Construir las imágenes
docker compose build

# 4. Levantar los servicios en segundo plano
docker compose up -d

# 5. Verificar que ambos servicios estén "healthy"
docker compose ps
```

Luego abrir **http://localhost:8080** en el navegador, o verificar desde la terminal:

```bash
curl -i http://localhost:8080/api/health
curl -s http://localhost:8080/api/appointments
curl -s "http://localhost:8080/api/appointments?specialty=Pediatr%C3%ADa&status=disponible"
```

## Endpoints de la API

| Método | Ruta                 | Descripción                                                                 |
|--------|----------------------|-----------------------------------------------------------------------------|
| GET    | `/api/health`        | Estado del servicio, versión y entorno.                                     |
| GET    | `/api/appointments`  | Horas disponibles. Filtros opcionales: `?specialty=` y `?status=`.          |

Cualquier otra ruta responde `404` en formato JSON y queda registrada como advertencia en el log de la API.

## Monitoreo

```bash
docker compose ps                 # Estado y healthchecks
docker logs portal-frontend       # Log de acceso de Nginx
docker logs portal-api            # Log de la API (Gunicorn + aplicación)
docker stats --no-stream          # CPU, memoria, red, I/O de bloque y PIDs
```

## Detener los servicios

```bash
docker compose down
```

## Pruebas locales de la API

```bash
cd api
python -m venv .venv
source .venv/bin/activate          # En Windows (Git Bash): source .venv/Scripts/activate
pip install -r requirements-dev.txt
pytest -v
```

## Pipeline de integración continua

El workflow `.github/workflows/devops-pipeline.yml` se ejecuta en cada `push` y `pull_request` hacia `main`:

1. **Validar configuración**: `docker compose config`, archivos obligatorios y `.env` fuera del repositorio.
2. **Controles de seguridad**: búsqueda de secretos con gitleaks y auditoría de dependencias con pip-audit.
3. **Pruebas de la API**: pytest.
4. **Build de imágenes y prueba de salud**: `docker compose build`, `up --wait` y prueba de humo con `curl`.
5. **Deploy simulado**: solo en `push` a `main` y si todos los jobs anteriores fueron exitosos.

## Seguridad

- `.env` excluido mediante `.gitignore`; solo se versiona `.env.example` con valores no sensibles.
- Versiones de dependencias e imágenes base fijadas explícitamente.
- La API se ejecuta con un usuario sin privilegios, `cap_drop: ALL` y `no-new-privileges`.
- Cabeceras de seguridad en Nginx y versión del servidor oculta (`server_tokens off`).
