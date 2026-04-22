from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/", response_model=List[schemas.ProductoInDB])
def read_productos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return crud.get_productos(db, skip=skip, limit=limit)


@router.get("/{producto_id}", response_model=schemas.ProductoInDB)
def read_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = crud.get_producto_by_id(db, producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@router.post("/", response_model=schemas.ProductoInDB, dependencies=[Depends(auth.get_current_admin)])
def create_producto(producto: schemas.ProductoCreate, db: Session = Depends(get_db)):
    return crud.create_producto(db, producto)


@router.put("/{producto_id}", response_model=schemas.ProductoInDB, dependencies=[Depends(auth.get_current_admin)])
def update_producto(producto_id: int, producto_update: schemas.ProductoUpdate, db: Session = Depends(get_db)):
    producto = crud.update_producto(db, producto_id, producto_update)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@router.delete("/{producto_id}", dependencies=[Depends(auth.get_current_admin)])
def delete_producto(producto_id: int, db: Session = Depends(get_db)):
    success = crud.delete_producto(db, producto_id)
    if not success:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"ok": True}
