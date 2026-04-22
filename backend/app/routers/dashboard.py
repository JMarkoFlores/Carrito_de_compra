from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metricas", response_model=schemas.MetricasResponse)
def get_metricas(
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_metricas(db)


@router.get("/ventas/evolucion", response_model=list[schemas.EvolucionVenta])
def get_evolucion_ventas(
    dias: int = 30,
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_evolucion_ventas(db, dias)


@router.get("/estadisticas", response_model=schemas.EstadisticasResponse)
def get_estadisticas(
    current_user: schemas.UsuarioInDB = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_estadisticas(db)
