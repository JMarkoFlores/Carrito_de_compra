from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta, date
from typing import Optional, List
from . import models, schemas


# ── Usuario ───────────────────────────────────────────────────────────────────
def get_user_by_id(db: Session, user_id: int):
    return db.query(models.Usuario).filter(models.Usuario.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.Usuario).filter(models.Usuario.email == email).first()


def create_user(db: Session, user: schemas.UsuarioCreate):
    from .auth import get_password_hash
    hashed_password = get_password_hash(user.password)
    db_user = models.Usuario(
        email=user.email,
        password_hash=hashed_password,
        nombre=user.nombre,
        rol=user.rol
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: schemas.UsuarioUpdate):
    from .auth import get_password_hash
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None
    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["password_hash"] = get_password_hash(update_data.pop("password"))
    for field, value in update_data.items():
        setattr(db_user, field, value)
    db.commit()
    db.refresh(db_user)
    return db_user


# ── Producto ──────────────────────────────────────────────────────────────────
def get_productos(db: Session, skip: int = 0, limit: int = 100, activo: bool = True):
    query = db.query(models.Producto).filter(models.Producto.activo == activo)
    return query.offset(skip).limit(limit).all()


def get_producto_by_id(db: Session, producto_id: int):
    return db.query(models.Producto).filter(models.Producto.id == producto_id).first()


def create_producto(db: Session, producto: schemas.ProductoCreate):
    db_producto = models.Producto(**producto.model_dump())
    db.add(db_producto)
    db.commit()
    db.refresh(db_producto)
    return db_producto


def update_producto(db: Session, producto_id: int, producto_update: schemas.ProductoUpdate):
    db_producto = get_producto_by_id(db, producto_id)
    if not db_producto:
        return None
    update_data = producto_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_producto, field, value)
    db.commit()
    db.refresh(db_producto)
    return db_producto


def delete_producto(db: Session, producto_id: int):
    db_producto = get_producto_by_id(db, producto_id)
    if not db_producto:
        return False
    db_producto.activo = False
    db.commit()
    return True


# ── Carrito ───────────────────────────────────────────────────────────────────
def get_carrito_activo(db: Session, usuario_id: int):
    return db.query(models.Carrito).filter(
        models.Carrito.usuario_id == usuario_id,
        models.Carrito.estado == models.CartStatus.activo
    ).first()


def create_carrito(db: Session, usuario_id: int):
    db_carrito = models.Carrito(usuario_id=usuario_id)
    db.add(db_carrito)
    db.commit()
    db.refresh(db_carrito)
    return db_carrito


def get_or_create_carrito_activo(db: Session, usuario_id: int):
    carrito = get_carrito_activo(db, usuario_id)
    if not carrito:
        carrito = create_carrito(db, usuario_id)
    return carrito


def add_item_to_carrito(db: Session, carrito_id: int, producto_id: int, cantidad: int):
    producto = get_producto_by_id(db, producto_id)
    if not producto or producto.stock < cantidad:
        raise ValueError("Producto no disponible o stock insuficiente")

    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.carrito_id == carrito_id,
        models.CarritoItem.producto_id == producto_id
    ).first()

    if item:
        item.cantidad += cantidad
        item.precio_unitario = producto.precio
    else:
        item = models.CarritoItem(
            carrito_id=carrito_id,
            producto_id=producto_id,
            cantidad=cantidad,
            precio_unitario=producto.precio
        )
        db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_carrito_item(db: Session, item_id: int, cantidad: int):
    item = db.query(models.CarritoItem).filter(models.CarritoItem.id == item_id).first()
    if not item:
        return None
    if cantidad <= 0:
        db.delete(item)
        db.commit()
        return None
    item.cantidad = cantidad
    db.commit()
    return item


def remove_carrito_item(db: Session, item_id: int):
    item = db.query(models.CarritoItem).filter(models.CarritoItem.id == item_id).first()
    if item:
        db.delete(item)
        db.commit()
        return True
    return False


def clear_carrito(db: Session, carrito_id: int):
    db.query(models.CarritoItem).filter(models.CarritoItem.carrito_id == carrito_id).delete()
    db.commit()


def checkout_carrito(db: Session, usuario_id: int):
    carrito = get_carrito_activo(db, usuario_id)
    if not carrito or not carrito.items:
        raise ValueError("Carrito vacío")

    total = 0
    for item in carrito.items:
        producto = get_producto_by_id(db, item.producto_id)
        if producto.stock < item.cantidad:
            raise ValueError(f"Stock insuficiente para {producto.nombre}")
        total += item.cantidad * item.precio_unitario

    db_pedido = models.Pedido(usuario_id=usuario_id, total=total)
    db.add(db_pedido)
    db.flush()

    for item in carrito.items:
        db_pedido_item = models.PedidoItem(
            pedido_id=db_pedido.id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            subtotal=item.cantidad * item.precio_unitario
        )
        db.add(db_pedido_item)
        producto = get_producto_by_id(db, item.producto_id)
        producto.stock -= item.cantidad
        db.add(producto)

    carrito.estado = models.CartStatus.finalizado
    db.add(carrito)
    db.commit()
    db.refresh(db_pedido)
    return db_pedido


# ── Pedido ────────────────────────────────────────────────────────────────────
def get_pedidos_by_usuario(db: Session, usuario_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Pedido).filter(models.Pedido.usuario_id == usuario_id)\
        .order_by(desc(models.Pedido.fecha)).offset(skip).limit(limit).all()


def get_pedido_by_id(db: Session, pedido_id: int):
    return db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()


def get_all_pedidos(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Pedido).order_by(desc(models.Pedido.fecha)).offset(skip).limit(limit).all()


def get_pedidos_by_date_range(db: Session, fecha_inicio: date, fecha_fin: date):
    # Convertir date a datetime para cubrir todo el día
    dt_inicio = datetime.combine(fecha_inicio, datetime.min.time())
    dt_fin = datetime.combine(fecha_fin, datetime.max.time())
    
    return db.query(models.Pedido).filter(
        models.Pedido.fecha >= dt_inicio,
        models.Pedido.fecha <= dt_fin
    ).order_by(models.Pedido.id.asc()).all()


# ── Dashboard ─────────────────────────────────────────────────────────────────
def get_metricas(db: Session):
    hoy = date.today()
    inicio_hoy = datetime.combine(hoy, datetime.min.time())
    fin_hoy = datetime.combine(hoy, datetime.max.time())

    ventas_hoy = db.query(func.sum(models.Pedido.total)).filter(
        models.Pedido.fecha >= inicio_hoy,
        models.Pedido.fecha <= fin_hoy
    ).scalar() or 0.0

    ingresos_totales = db.query(func.sum(models.Pedido.total)).scalar() or 0.0

    producto_mas_vendido = db.query(
        models.Producto.id,
        models.Producto.nombre,
        func.sum(models.PedidoItem.cantidad).label('total_vendido')
    ).join(models.PedidoItem, models.Producto.id == models.PedidoItem.producto_id)\
        .group_by(models.Producto.id)\
        .order_by(desc('total_vendido')).first()

    producto_data = None
    if producto_mas_vendido:
        producto_data = {
            "id": producto_mas_vendido.id,
            "nombre": producto_mas_vendido.nombre,
            "total_vendido": producto_mas_vendido.total_vendido
        }

    return {
        "ventas_hoy": ventas_hoy,
        "producto_mas_vendido": producto_data,
        "ingresos_totales": ingresos_totales
    }


def get_evolucion_ventas(db: Session, dias: int = 30):
    fecha_limite = datetime.now() - timedelta(days=dias)
    resultados = db.query(
        func.date(models.Pedido.fecha).label('fecha'),
        func.sum(models.Pedido.total).label('total')
    ).filter(models.Pedido.fecha >= fecha_limite)\
        .group_by(func.date(models.Pedido.fecha))\
        .order_by('fecha').all()
    return [{"fecha": r.fecha.isoformat(), "total": r.total} for r in resultados]


def get_estadisticas(db: Session):
    compras_por_usuario = db.query(
        models.Pedido.usuario_id,
        func.sum(models.Pedido.total).label('total_gastado')
    ).group_by(models.Pedido.usuario_id).subquery()

    promedio = db.query(func.avg(compras_por_usuario.c.total_gastado)).scalar() or 0.0

    distribucion = db.query(
        models.Producto.categoria,
        func.sum(models.PedidoItem.cantidad).label('total_vendido')
    ).join(models.PedidoItem, models.Producto.id == models.PedidoItem.producto_id)\
        .group_by(models.Producto.categoria).all()

    distribucion_dict = {row.categoria: row.total_vendido for row in distribucion if row.categoria}

    frecuencia = db.query(
        func.date(models.Pedido.fecha).label('fecha'),
        func.count(models.Pedido.id).label('num_pedidos')
    ).group_by(func.date(models.Pedido.fecha)).order_by('fecha').limit(30).all()

    frecuencia_dict = {str(r.fecha): r.num_pedidos for r in frecuencia}

    return {
        "promedio_compra_por_usuario": promedio,
        "distribucion_categorias": distribucion_dict,
        "frecuencia_compras": frecuencia_dict
    }
