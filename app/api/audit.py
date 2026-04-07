from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.database import get_db

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get("/recent")
def get_recent_logs(db: Session = Depends(get_db)):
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
        LIMIT 10
        """
    )

    try:
        rows = db.execute(query).fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception:
        return []
