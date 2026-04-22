from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, productos, carrito, pedidos, dashboard, reportes
from .database import engine, Base

# Crear tablas (en producción usar migraciones Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Shopping Cart API", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:80",
        "http://localhost:4200",
        "http://localhost:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(carrito.router)
app.include_router(pedidos.router)
app.include_router(dashboard.router)
app.include_router(reportes.router)


@app.get("/")
def root():
    return {"message": "Shopping Cart API v1.0.0"}
