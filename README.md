# 💞 Heartbeat — Backend

Backend de la app de parejas **Heartbeat**, construido con FastAPI + PostgreSQL + WebSockets.

## Stack
- **FastAPI** 0.111 (async)
- **PostgreSQL 16** (vía SQLAlchemy async + asyncpg)
- **Docker + Docker Compose**
- **Nginx** (proxy inverso + SSL)

## Estructura
```
heartbeat-backend/
├── docker-compose.yml
├── Dockerfile
├── nginx.conf
├── requirements.txt
├── .env.example          ← Copia a .env y rellena
└── app/
    ├── main.py           ← Punto de entrada FastAPI
    ├── config.py         ← Variables de entorno
    ├── database.py       ← Conexión async PostgreSQL
    ├── models/           ← Tablas: users, couples, buttons
    ├── schemas/          ← Validación Pydantic
    ├── routers/          ← Endpoints REST + WebSocket
    └── services/         ← Lógica: auth, WS manager, videos
```

## Endpoints

| Método | URL | Descripción |
|--------|-----|-------------|
| POST | `/api/v1/auth/create-user` | Registra Usuario A, genera código |
| POST | `/api/v1/auth/join-couple` | Registra Usuario B, vincula pareja |
| POST | `/api/v1/auth/refresh-fcm` | Actualiza FCM token (opcional) |
| POST | `/api/v1/button/configure` | Sube video + configura botón |
| GET  | `/api/v1/button/config` | Obtiene config del botón |
| POST | `/api/v1/trigger/send` | Envía señal vía REST (fallback) |
| GET  | `/api/v1/videos/{couple_id}.mp4` | Sirve el video (autenticado) |
| WS   | `/ws/{user_id}?token={jwt}` | Conexión WebSocket persistente |
| GET  | `/health` | Health check |

## Despliegue en VPS

### 1. Clonar y configurar
```bash
git clone <tu-repo>
cd heartbeat-backend

# Copiar y editar variables de entorno
cp .env.example .env
nano .env
```

### 2. Editar nginx.conf
Reemplaza `tudominio.com` con tu dominio real.

### 3. SSL con Let's Encrypt (antes de levantar nginx)
```bash
# En el VPS, instala certbot
apt install certbot
certbot certonly --standalone -d tudominio.com
```

### 4. Crear carpeta de videos
```bash
mkdir -p data/videos
```

### 5. Levantar con Docker Compose
```bash
docker compose up -d --build
```

### 6. Verificar
```bash
curl https://tudominio.com/health
# → {"status":"ok","service":"heartbeat"}
```

## Desarrollo local (sin SSL)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Necesitas una PostgreSQL local, ajusta DATABASE_URL en .env
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/heartbeat

uvicorn app.main:app --reload --port 8000
```

Documentación interactiva disponible en: http://localhost:8000/docs
