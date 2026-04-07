import pandas as pd
from io import BytesIO

class AnalyticsService:

    def get_sales_chart(self, db):
     return self.repository.get_sales_by_date(db)


    def __init__(self, repository):
        self.repository = repository

    # 🔥 ESTE MÉTODO ES EL QUE FALTA
    def get_metrics(self, db):
        kpis = self.repository.get_kpis(db)

        return {
            "total_orders": kpis["total_orders"],
            "total_sales": float(kpis["total_sales"]),
            "average_order_value": float(kpis["avg_order"])
        }
    def get_top_products(self, db):
      return self.repository.get_top_products(db)
    

    def export_sales(self, db, format_type="excel"):
        try:
            df = self.repository.get_orders_data(db)
            if df.empty:
                return None, None

            if format_type == "csv":
                return df.to_csv(index=False).encode('utf-8'), "text/csv"

            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df_excel = df.rename(columns={
                    'order_id': 'ID Pedido',
                    'total_orden': 'Total ($)',
                    'order_date': 'Fecha',
                    'status': 'Estado',
                    'product_name': 'Producto',
                    'quantity': 'Cantidad'
                })
                df_excel.to_excel(writer, index=False, sheet_name='Ventas_TechCol')

            return output.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        except Exception as e:
            print(f"Error en exportación: {e}")
            return None, str(e)
        