from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.security import require_admin
from app.db.database import get_db
from app.repositories.report_repository import ReportRepository
from app.services.analytics_service import AnalyticsService
from app.services.backend_gateway import BackendAnalyticsGateway

router = APIRouter(prefix="/reports", tags=["Reportes TechCol"])
service = AnalyticsService(ReportRepository())
backend_gateway = BackendAnalyticsGateway()


def _extract_bearer_token(request: Request) -> str:
    auth_header = request.headers.get("Authorization", "").strip()
    if auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()
    return ""


@router.get("/dashboard")
def get_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        return {
            "kpis": service.get_metrics(db),
            "sales_chart": service.get_sales_chart(db),
            "top_products": service.get_top_products(db),
        }
    except OperationalError:
        orders = backend_gateway.get_orders(_extract_bearer_token(request))
        return service.build_dashboard_from_orders(orders)


@router.get("/metricas")
def get_techcol_metrics(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        return service.get_metrics(db)
    except OperationalError:
        orders = backend_gateway.get_orders(_extract_bearer_token(request))
        return service.get_metrics_from_orders(orders)


@router.get("/sales-chart")
def get_sales_chart(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        return service.get_sales_chart(db)
    except OperationalError:
        orders = backend_gateway.get_orders(_extract_bearer_token(request))
        return service.get_sales_chart_from_orders(orders)


@router.get("/top-products")
def get_top_products(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        return service.get_top_products(db)
    except OperationalError:
        orders = backend_gateway.get_orders(_extract_bearer_token(request))
        return service.get_top_products_from_orders(orders)


@router.get("/exportar")
def export_report(
    request: Request,
    format: str = Query("excel", pattern="^(excel|csv)$"),
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        try:
            content, media_type = service.export_sales(db, format)
        except OperationalError:
            orders = backend_gateway.get_orders(_extract_bearer_token(request))
            content, media_type = service.export_sales_from_orders(orders, format)

        if not content or not media_type:
            raise HTTPException(
                status_code=404,
                detail="No hay datos suficientes para exportar el reporte.",
            )

        file_extension = "xlsx" if format == "excel" else "csv"
        headers = {
            "Content-Disposition": f'attachment; filename="reporte_techcol.{file_extension}"'
        }

        return Response(
            content=content,
            media_type=media_type,
            headers=headers,
        )
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"No se pudo generar el reporte: {exc}",
        ) from exc


@router.get("/sales/excel")
def export_sales_excel(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    return export_report(request=request, format="excel", db=db, user=user)


@router.get("/sales/csv")
def export_sales_csv(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    return export_report(request=request, format="csv", db=db, user=user)


@router.get("/audit/recent")
def get_recent_logs(
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    try:
        return service.get_recent_audit_logs(db, limit=limit)
    except OperationalError:
        return backend_gateway.get_recent_audit_logs(
            _extract_bearer_token(request),
            limit=limit,
        )
