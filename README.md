# Analitycs

API de analytics para TechCol construida con FastAPI.

## Configuracion

1. Copia `.env.example` a `.env`
2. Si no defines `DB_URL`, la API usara por defecto `mysql+pymysql://root:@localhost:3306/techcop_db_dev`, igual que el backend Java en desarrollo
3. Si defines `DB_URL` o `BD_URL` en formato JDBC (`jdbc:mysql://...`), la API lo normaliza automaticamente a SQLAlchemy
4. Configura `BACKEND_API_URL` si quieres que la API use el backend Java como respaldo cuando MySQL no este disponible
5. Usa el mismo `JWT_SECRET` configurado en el backend Java

## Ejecucion

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints principales

- `GET /reports/dashboard`
- `GET /reports/audit/recent`
- `GET /reports/sales/csv`
- `GET /reports/sales/excel`

Si MySQL falla por credenciales o conectividad, la API intenta reconstruir dashboard, bitacora y exportes desde el backend principal usando el mismo Bearer token del usuario administrador.
