import httpx
from fastapi import HTTPException, status

from app.core.config import settings


class BackendAnalyticsGateway:
    def __init__(self):
        self.base_url = settings.BACKEND_API_URL.rstrip("/")
        self.timeout = settings.BACKEND_TIMEOUT

    def _build_headers(self, bearer_token: str) -> dict:
        headers = {"Accept": "application/json"}
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        return headers

    def _get_json(self, path: str, bearer_token: str):
        url = f"{self.base_url}{path}"

        try:
            response = httpx.get(
                url,
                headers=self._build_headers(bearer_token),
                timeout=self.timeout,
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="No se pudo consultar el backend principal para analytics.",
            ) from exc

        if response.status_code == status.HTTP_401_UNAUTHORIZED:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="No autorizado para consultar analytics.",
            )

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="El backend principal no pudo responder la consulta de analytics.",
            ) from exc

        return response.json()

    def get_orders(self, bearer_token: str):
        return self._get_json("/order", bearer_token)

    def get_recent_audit_logs(self, bearer_token: str, limit: int = 10):
        logs = self._get_json("/audit-logs", bearer_token)
        if not isinstance(logs, list):
            return []
        return logs[:limit]
