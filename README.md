# 🛒 Shopping Cart System

Sistema web completo para automatizar un carrito de compras.

## Tecnologías

| Capa       | Tecnología                  |
|------------|-----------------------------|
| Frontend 1 | Angular 17                  |
| Frontend 2 | Python + Streamlit          |
| Backend    | Python + FastAPI            |
| Base datos | PostgreSQL 14               |
| Contenedor | Docker + Docker Compose     |

---

## Estructura del proyecto

```
shopping-cart-system/
├── backend/                  ← FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── crud.py
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── productos.py
│   │   │   ├── carrito.py
│   │   │   ├── pedidos.py
│   │   │   ├── dashboard.py
│   │   │   └── reportes.py
│   │   └── utils/
│   │       └── report_generator.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
├── frontend-angular/         ← Angular 17
│   ├── src/app/
│   │   ├── modules/          ← auth, productos, carrito, pedidos, reportes
│   │   ├── services/         ← auth, producto, cart, pedido, reporte
│   │   ├── guards/           ← auth.guard, admin.guard
│   │   └── interceptors/     ← auth.interceptor
│   ├── Dockerfile
│   └── nginx.conf
├── frontend-streamlit/       ← Streamlit Dashboard
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
└── docker-compose.yml
```

---

## 🚀 Opción 1 — Levantar con Docker Compose (recomendado)

### Requisitos
- Docker Desktop instalado y corriendo
- Docker Compose v2

### Pasos

```bash
# 1. Clonar / descomprimir el proyecto
cd shopping-cart-system

# 2. Levantar todos los servicios
docker-compose up --build

# 3. Acceder a:
#    Angular:        http://localhost
#    Streamlit:      http://localhost:8501
#    FastAPI Docs:   http://localhost:8000/docs
```

---

## 🛠 Opción 2 — Ejecutar en local (sin Docker)

### Requisitos previos
- Python 3.10+
- Node.js 18+ y Angular CLI (`npm install -g @angular/cli`)
- PostgreSQL corriendo localmente

### 1. Backend

```bash
cd backend

# Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu cadena de conexión a PostgreSQL

# Ejecutar
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Angular

```bash
cd frontend-angular

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
ng serve --port 4200

# Abrir: http://localhost:4200
```

### 3. Frontend Streamlit

```bash
cd frontend-streamlit

pip install -r requirements.txt

streamlit run app.py --server.port 8501

# Abrir: http://localhost:8501
```

---

## 🔑 Crear usuario administrador

Después de levantar el backend, ve a:

```
http://localhost:8000/docs
```

Usa el endpoint `POST /auth/registro` con:

```json
{
  "email": "admin@admin.com",
  "nombre": "Administrador",
  "password": "admin123",
  "rol": "admin"
}
```

---

## 📋 Endpoints principales

| Método | Endpoint                          | Descripción                         |
|--------|-----------------------------------|-------------------------------------|
| POST   | /auth/registro                    | Registrar usuario                   |
| POST   | /auth/login                       | Login → retorna JWT                 |
| GET    | /productos                        | Listar productos                    |
| POST   | /productos                        | Crear producto (admin)              |
| GET    | /carrito                          | Ver carrito activo                  |
| POST   | /carrito/items                    | Agregar item al carrito             |
| POST   | /carrito/checkout                 | Finalizar compra                    |
| GET    | /pedidos                          | Ver pedidos del usuario             |
| GET    | /dashboard/metricas               | KPIs del dashboard                  |
| GET    | /dashboard/ventas/evolucion       | Evolución de ventas 30 días         |
| GET    | /dashboard/estadisticas           | Estadísticas descriptivas           |
| GET    | /reportes/operacional             | Reporte PDF operacional (admin)     |
| GET    | /reportes/gestion                 | Reporte PDF gestión (admin)         |

---

## 🔐 Seguridad

- Contraseñas hasheadas con **bcrypt**
- Autenticación **JWT** stateless
- Protección de rutas por **rol** (cliente / admin)
- **CORS** configurado

---

## 📦 Variables de entorno (backend/.env)

```
DATABASE_URL=postgresql://user:password@localhost:5432/shopping
SECRET_KEY=cambia-esta-clave-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 📄 Reportes PDF

Los reportes se generan con **ReportLab** desde el backend:

- **Reporte Operacional**: listado de pedidos por rango de fechas
- **Reporte de Gestión**: KPIs, distribución por categoría, evolución de ventas

Ambos son descargables desde Angular y desde Streamlit.
