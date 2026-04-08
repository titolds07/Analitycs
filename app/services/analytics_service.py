from io import BytesIO

import pandas as pd


class AnalyticsService:
    def __init__(self, repository):
        self.repository = repository

    def _normalize_orders(self, orders):
        return orders if isinstance(orders, list) else []

    def _order_rows_from_backend(self, orders):
        rows = []

        for order in self._normalize_orders(orders):
            order_id = order.get("orderId") or order.get("order_id")
            total = order.get("orderPrice") or order.get("order_price") or 0
            order_date = (
                order.get("orderDate")
                or order.get("order_date")
                or order.get("createdAt")
                or order.get("created_at")
            )
            status = order.get("status") or ""
            details = order.get("orderDetails") or order.get("order_details") or []

            if not details:
                rows.append(
                    {
                        "order_id": order_id,
                        "total_orden": total,
                        "order_date": order_date,
                        "status": status,
                        "product_name": "",
                        "quantity": 0,
                    }
                )
                continue

            for detail in details:
                product = detail.get("product") or {}
                rows.append(
                    {
                        "order_id": order_id,
                        "total_orden": total,
                        "order_date": order_date,
                        "status": status,
                        "product_name": product.get("productName")
                        or product.get("product_name")
                        or product.get("name")
                        or "",
                        "quantity": detail.get("quantity") or 0,
                    }
                )

        return rows

    def _build_export_dataframe(self, rows):
        if not rows:
            return pd.DataFrame()

        df = pd.DataFrame(rows)
        return df.rename(
            columns={
                "order_id": "ID Pedido",
                "total_orden": "Total ($)",
                "order_date": "Fecha",
                "status": "Estado",
                "product_name": "Producto",
                "quantity": "Cantidad",
            }
        )

    def _export_dataframe(self, df_export, format_type="excel"):
        if df_export.empty:
            return None, None

        if format_type == "csv":
            return df_export.to_csv(index=False).encode("utf-8-sig"), "text/csv"

        if format_type != "excel":
            raise ValueError("Formato de exportacion no soportado.")

        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df_export.to_excel(writer, index=False, sheet_name="Ventas_TechCol")

        return (
            output.getvalue(),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    def get_sales_chart(self, db):
        return self.repository.get_sales_by_date(db)

    def get_metrics(self, db):
        kpis = self.repository.get_kpis(db)

        return {
            "total_orders": kpis["total_orders"],
            "total_sales": float(kpis["total_sales"]),
            "average_order_value": float(kpis["avg_order"]),
        }

    def get_top_products(self, db):
        return self.repository.get_top_products(db)

    def get_recent_audit_logs(self, db, limit=10):
        return self.repository.get_recent_audit_logs(db, limit=limit)

    def export_sales(self, db, format_type="excel"):
        df = self.repository.get_orders_data(db)
        return self._export_dataframe(self._build_export_dataframe(df.to_dict("records")), format_type)

    def get_metrics_from_orders(self, orders):
        normalized_orders = self._normalize_orders(orders)
        total_orders = len(normalized_orders)
        total_sales = sum(
            float(order.get("orderPrice") or order.get("order_price") or 0)
            for order in normalized_orders
        )

        return {
            "total_orders": total_orders,
            "total_sales": total_sales,
            "average_order_value": (total_sales / total_orders) if total_orders else 0.0,
        }

    def get_sales_chart_from_orders(self, orders):
        grouped = {}

        for order in self._normalize_orders(orders):
            raw_date = (
                order.get("orderDate")
                or order.get("order_date")
                or order.get("createdAt")
                or order.get("created_at")
            )
            date_key = str(raw_date or "Sin fecha")[:10]
            grouped[date_key] = grouped.get(date_key, 0.0) + float(
                order.get("orderPrice") or order.get("order_price") or 0
            )

        return [
            {"date": date_key, "sales": value}
            for date_key, value in sorted(grouped.items(), key=lambda item: item[0])
        ]

    def get_top_products_from_orders(self, orders):
        totals = {}

        for row in self._order_rows_from_backend(orders):
            product_name = row.get("product_name") or "Sin producto"
            totals[product_name] = totals.get(product_name, 0) + int(row.get("quantity") or 0)

        ranked = [
            {"product_name": product_name, "total_sold": total_sold}
            for product_name, total_sold in totals.items()
        ]
        ranked.sort(key=lambda item: item["total_sold"], reverse=True)
        return ranked[:5]

    def build_dashboard_from_orders(self, orders):
        return {
            "kpis": self.get_metrics_from_orders(orders),
            "sales_chart": self.get_sales_chart_from_orders(orders),
            "top_products": self.get_top_products_from_orders(orders),
        }

    def export_sales_from_orders(self, orders, format_type="excel"):
        rows = self._order_rows_from_backend(orders)
        return self._export_dataframe(self._build_export_dataframe(rows), format_type)
