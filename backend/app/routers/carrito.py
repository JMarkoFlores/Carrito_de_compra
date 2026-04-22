from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import crud, schemas, auth, models
from ..database import get_db

router = APIRouter(prefix="/carrito", tags=["carrito"])


@router.get("/", response_model=schemas.CarritoResponse)
def read_carrito(
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    carrito = crud.get_or_create_carrito_activo(db, current_user.id)
    items = []
    total = 0
    for item in carrito.items:
        items.append(schemas.CarritoItemResponse(
            id=item.id,
            carrito_id=item.carrito_id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            nombre=item.producto.nombre,
            subtotal=item.cantidad * item.precio_unitario
        ))
        total += item.cantidad * item.precio_unitario

    return schemas.CarritoResponse(
        id=carrito.id,
        usuario_id=carrito.usuario_id,
        estado=carrito.estado,
        fecha_creacion=carrito.fecha_creacion,
        fecha_actualizacion=carrito.fecha_actualizacion,
        items=items,
        total=total
    )


@router.post("/items", response_model=schemas.CarritoItemInDB)
def add_item(
    item: schemas.CarritoItemCreate,
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    carrito = crud.get_or_create_carrito_activo(db, current_user.id)
    try:
        new_item = crud.add_item_to_carrito(db, carrito.id, item.producto_id, item.cantidad)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return new_item


@router.put("/items/{item_id}", response_model=schemas.CarritoItemInDB)
def update_item(
    item_id: int,
    item_update: schemas.CarritoItemUpdate,
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    carrito = crud.get_or_create_carrito_activo(db, current_user.id)
    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.id == item_id,
        models.CarritoItem.carrito_id == carrito.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    updated = crud.update_carrito_item(db, item_id, item_update.cantidad)
    if not updated:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return updated


@router.delete("/items/{item_id}")
def remove_item(
    item_id: int,
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    carrito = crud.get_or_create_carrito_activo(db, current_user.id)
    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.id == item_id,
        models.CarritoItem.carrito_id == carrito.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    success = crud.remove_carrito_item(db, item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return {"ok": True}


@router.post("/checkout", response_model=schemas.PedidoInDB)
def checkout(
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    try:
        pedido = crud.checkout_carrito(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return pedido
