from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


@router.get("/", response_model=List[schemas.PedidoResponse])
def read_pedidos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.rol == schemas.UserRole.admin:
        pedidos = crud.get_all_pedidos(db, skip=skip, limit=limit)
    else:
        pedidos = crud.get_pedidos_by_usuario(db, current_user.id, skip=skip, limit=limit)

    result = []
    for pedido in pedidos:
        items = []
        for item in pedido.items:
            items.append(schemas.PedidoItemResponse(
                id=item.id,
                pedido_id=item.pedido_id,
                producto_id=item.producto_id,
                cantidad=item.cantidad,
                precio_unitario=item.precio_unitario,
                subtotal=item.subtotal,
                nombre=item.producto.nombre
            ))
        result.append(schemas.PedidoResponse(
            id=pedido.id,
            usuario_id=pedido.usuario_id,
            fecha=pedido.fecha,
            total=pedido.total,
            estado=pedido.estado,
            items=items
        ))
    return result


@router.get("/{pedido_id}", response_model=schemas.PedidoResponse)
def read_pedido(
    pedido_id: int,
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    pedido = crud.get_pedido_by_id(db, pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if current_user.rol != schemas.UserRole.admin and pedido.usuario_id != current_user.id:
        raise HTTPException(status_code=403, detail="No autorizado")

    items = []
    for item in pedido.items:
        items.append(schemas.PedidoItemResponse(
            id=item.id,
            pedido_id=item.pedido_id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            subtotal=item.subtotal,
            nombre=item.producto.nombre
        ))
    return schemas.PedidoResponse(
        id=pedido.id,
        usuario_id=pedido.usuario_id,
        fecha=pedido.fecha,
        total=pedido.total,
        estado=pedido.estado,
        items=items
    )
