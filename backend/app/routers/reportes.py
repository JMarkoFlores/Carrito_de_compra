from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from datetime import date
from .. import crud, auth
from ..database import get_db
from ..utils.report_generator import generate_operational_report, generate_management_report

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/operacional")
def reporte_operacional(
    fecha_inicio: date = Query(..., description="Fecha inicio YYYY-MM-DD"),
    fecha_fin: date = Query(..., description="Fecha fin YYYY-MM-DD"),
    current_user=Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    pedidos = crud.get_pedidos_by_date_range(db, fecha_inicio, fecha_fin)
    pdf_buffer = generate_operational_report(pedidos, fecha_inicio, fecha_fin)
    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                f"attachment; filename=reporte_operacional_{fecha_inicio}_{fecha_fin}.pdf"
        }
    )


@router.get("/gestion")
def reporte_gestion(
    current_user=Depends(auth.get_current_admin),
    db: Session = Depends(get_db)
):
    metricas = crud.get_metricas(db)
    estadisticas = crud.get_estadisticas(db)
    evolucion = crud.get_evolucion_ventas(db, dias=30)
    pdf_buffer = generate_management_report(metricas, estadisticas, evolucion)
    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_gestion.pdf"}
    )
