import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


class ReportRepository:
    def get_orders_data(self, db: Session):
        query = text(
            """
            SELECT
                o.order_id,
                o.order_price AS total_orden,
                o.order_date,
                o.status,
                p.product_name,
                od.quantity
            FROM orders o
            LEFT JOIN order_details od ON o.order_id = od.order_id
            LEFT JOIN products p ON od.product_id = p.product_id
            ORDER BY o.order_date DESC, o.order_id DESC
            """
        )

        result = db.execute(query)
        rows = result.fetchall()

        if not rows:
            return pd.DataFrame()

        return pd.DataFrame([dict(row._mapping) for row in rows])

    def get_kpis(self, db: Session):
        query = text(
            """
            SELECT
                COUNT(*) AS total_orders,
                COALESCE(SUM(order_price), 0) AS total_sales,
                COALESCE(AVG(order_price), 0) AS avg_order
            FROM orders
            """
        )

        result = db.execute(query).fetchone()
        return dict(result._mapping)

    def get_sales_by_date(self, db: Session):
        query = text(
            """
            SELECT
                DATE(order_date) AS date,
                COALESCE(SUM(order_price), 0) AS sales
            FROM orders
            GROUP BY DATE(order_date)
            ORDER BY date
            """
        )

        result = db.execute(query).fetchall()
        return [dict(row._mapping) for row in result]

    def get_top_products(self, db: Session):
        query = text(
            """
            SELECT
                p.product_name,
                COALESCE(SUM(od.quantity), 0) AS total_sold
            FROM order_details od
            JOIN products p ON od.product_id = p.product_id
            GROUP BY p.product_name
            ORDER BY total_sold DESC
            LIMIT 5
            """
        )

        result = db.execute(query).fetchall()
        return [dict(row._mapping) for row in result]

    def get_recent_audit_logs(self, db: Session, limit: int = 10):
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

        result = db.execute(query, {"limit": limit}).fetchall()
        return [dict(row._mapping) for row in result]
