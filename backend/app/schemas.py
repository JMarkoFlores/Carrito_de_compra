from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class UserRole(str, Enum):
    cliente = "cliente"
    admin = "admin"


class CartStatus(str, Enum):
    activo = "activo"
    finalizado = "finalizado"


# ── Usuario ──────────────────────────────────────────────────────────────────
class UsuarioBase(BaseModel):
    email: EmailStr
    nombre: Optional[str] = None
    rol: UserRole = UserRole.cliente


class UsuarioCreate(UsuarioBase):
    password: str = Field(..., min_length=4)


class UsuarioUpdate(BaseModel):
    email: Optional[EmailStr] = None
    nombre: Optional[str] = None
    password: Optional[str] = None


class UsuarioInDB(UsuarioBase):
    id: int
    fecha_registro: datetime
    model_config = ConfigDict(from_attributes=True)


# ── Producto ──────────────────────────────────────────────────────────────────
class ProductoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    categoria: Optional[str] = None
    imagen_url: Optional[str] = None
    activo: bool = True


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    categoria: Optional[str] = None
    imagen_url: Optional[str] = None
    activo: Optional[bool] = None


class ProductoInDB(ProductoBase):
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


# ── Carrito Item ──────────────────────────────────────────────────────────────
class CarritoItemBase(BaseModel):
    producto_id: int
    cantidad: int = Field(..., gt=0)


class CarritoItemCreate(CarritoItemBase):
    pass


class CarritoItemUpdate(BaseModel):
    cantidad: int = Field(..., gt=0)


class CarritoItemInDB(CarritoItemBase):
    id: int
    carrito_id: int
    precio_unitario: float
    model_config = ConfigDict(from_attributes=True)


class CarritoItemResponse(CarritoItemInDB):
    nombre: str
    subtotal: float


# ── Carrito ───────────────────────────────────────────────────────────────────
class CarritoInDB(BaseModel):
    id: int
    usuario_id: int
    estado: CartStatus
    fecha_creacion: datetime
    fecha_actualizacion: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class CarritoResponse(CarritoInDB):
    items: List[CarritoItemResponse] = []
    total: float = 0


# ── Pedido Item ───────────────────────────────────────────────────────────────
class PedidoItemBase(BaseModel):
    producto_id: int
    cantidad: int
    precio_unitario: float


class PedidoItemInDB(PedidoItemBase):
    id: int
    pedido_id: int
    subtotal: float
    model_config = ConfigDict(from_attributes=True)


class PedidoItemResponse(PedidoItemInDB):
    nombre: str


# ── Pedido ────────────────────────────────────────────────────────────────────
class PedidoBase(BaseModel):
    total: float


class PedidoCreate(PedidoBase):
    pass


class PedidoInDB(PedidoBase):
    id: int
    usuario_id: int
    fecha: datetime
    estado: str
    model_config = ConfigDict(from_attributes=True)


class PedidoResponse(PedidoInDB):
    items: List[PedidoItemResponse] = []


# ── Auth ──────────────────────────────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ── Dashboard ─────────────────────────────────────────────────────────────────
class MetricasResponse(BaseModel):
    ventas_hoy: float
    producto_mas_vendido: Optional[dict] = None
    ingresos_totales: float


class EvolucionVenta(BaseModel):
    fecha: str
    total: float


class EstadisticasResponse(BaseModel):
    promedio_compra_por_usuario: float
    distribucion_categorias: dict
    frecuencia_compras: dict


# ── Reportes ──────────────────────────────────────────────────────────────────
class ReporteOperacionalParams(BaseModel):
    fecha_inicio: datetime
    fecha_fin: datetime
