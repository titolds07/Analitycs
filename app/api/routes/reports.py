from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.repositories.report_repository import ReportRepository
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/reports", tags=["Reportes TechCol"])
service = AnalyticsService(ReportRepository())


def get_current_admin():
    user = {"role": "ROLE_ADMIN"}

    if user["role"] != "ROLE_ADMIN":
        raise HTTPException(status_code=403, detail="No autorizado")

    return user


def get_recent_audit_logs(db: Session, limit: int = 10):
    query = text(
        """
        SELECT
            id,
            action,
            user,
            entity,
            entity_id AS entityId,
            timestamp,
            details
        FROM audit_logs
        ORDER BY timestamp DESC
        LIMIT :limit
        """
    )

    try:
        rows = db.execute(query, {"limit": limit}).fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception:
        return []


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_admin),
):
    return {
        "kpis": service.get_metrics(db),
        "sales_chart": service.get_sales_chart(db),
        "top_products": service.get_top_products(db),
    }


@router.get("/metricas")
def get_techcol_metrics(db: Session = Depends(get_db)):
    return service.get_metrics(db)


@router.get("/sales-chart")
def get_sales_chart(db: Session = Depends(get_db)):
    return service.get_sales_chart(db)


@router.get("/top-products")
def get_top_products(db: Session = Depends(get_db)):
    return service.get_top_products(db)


@router.get("/exportar")
def export_report(format: str = "excel", db: Session = Depends(get_db)):
    try:
        content, media_type = service.export_sales(db, format)

        if not content:
            return {"message": f"Error interno o sin datos. Detalles: {media_type}"}

        file_ext = "xlsx" if format == "excel" else "csv"
        headers = {
            "Content-Disposition": f"attachment; filename=reporte_techcol.{file_ext}"
        }

        return Response(content=content, media_type=media_type, headers=headers)
    except Exception as exc:
        return {"error_critico": str(exc)}


@router.get("/sales/excel")
def export_sales_excel(db: Session = Depends(get_db)):
    return export_report(format="excel", db=db)


@router.get("/sales/csv")
def export_sales_csv(db: Session = Depends(get_db)):
    return export_report(format="csv", db=db)


@router.get("/audit/recent")
def get_recent_logs(db: Session = Depends(get_db)):
    return get_recent_audit_logs(db, limit=10)
