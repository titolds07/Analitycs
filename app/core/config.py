import os
from urllib.parse import parse_qsl, quote_plus, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DB_HOST = "localhost"
DEFAULT_DB_PORT = "3306"
DEFAULT_DB_NAME = "techcop_db_dev"
DEFAULT_DB_USER = "root"
DEFAULT_DB_PASSWORD = ""


def _parse_csv_env(name: str, default: str = ""):
    raw_value = os.getenv(name, default)
    return [item.strip() for item in str(raw_value).split(",") if item.strip()]


def _normalize_database_url(raw_url: str) -> str:
    normalized = str(raw_url or "").strip()
    if not normalized:
        return ""

    if normalized.startswith("jdbc:mysql://"):
        normalized = normalized.replace("jdbc:mysql://", "mysql+pymysql://", 1)

    if normalized.startswith("mysql://"):
        normalized = normalized.replace("mysql://", "mysql+pymysql://", 1)

    parsed = urlsplit(normalized)
    filtered_query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key not in {"useSSL", "serverTimezone"}
    ]

    return urlunsplit(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            urlencode(filtered_query, doseq=True),
            parsed.fragment,
        )
    )


def _build_default_database_url() -> str:
    username = os.getenv("DB_USER") or os.getenv("BD_USERNAME") or DEFAULT_DB_USER
    password = os.getenv("DB_PASSWORD") or os.getenv("BD_PASSWORD") or DEFAULT_DB_PASSWORD
    host = os.getenv("DB_HOST", DEFAULT_DB_HOST)
    port = os.getenv("DB_PORT", DEFAULT_DB_PORT)
    database = os.getenv("DB_NAME", DEFAULT_DB_NAME)

    credentials = quote_plus(username)
    if password:
        credentials = f"{credentials}:{quote_plus(password)}"
    else:
        credentials = f"{credentials}:"

    return f"mysql+pymysql://{credentials}@{host}:{port}/{database}"


def _inject_database_credentials(database_url: str) -> str:
    parsed = urlsplit(database_url)
    if parsed.username:
        return database_url

    username = os.getenv("DB_USER") or os.getenv("BD_USERNAME") or ""
    password = os.getenv("DB_PASSWORD") or os.getenv("BD_PASSWORD") or ""
    if not username:
        return database_url

    host = parsed.hostname or ""
    if not host:
        return database_url

    credentials = quote_plus(username)
    if password:
        credentials = f"{credentials}:{quote_plus(password)}"

    netloc = f"{credentials}@{host}"
    if parsed.port:
        netloc = f"{netloc}:{parsed.port}"

    return urlunsplit(
        (
            parsed.scheme,
            netloc,
            parsed.path,
            parsed.query,
            parsed.fragment,
        )
    )


def _resolve_database_url() -> str:
    configured_url = os.getenv("DB_URL") or os.getenv("BD_URL")
    if configured_url:
        return _inject_database_credentials(_normalize_database_url(configured_url))

    return _build_default_database_url()


class Settings:
    PROJECT_NAME: str = "TechCol Analytics"
    DATABASE_URL: str = _resolve_database_url()
    BACKEND_API_URL: str = os.getenv("BACKEND_API_URL", "http://localhost:8080/api")
    BACKEND_TIMEOUT: float = float(os.getenv("BACKEND_TIMEOUT", "20"))
    JWT_SECRET: str = os.getenv(
        "JWT_SECRET",
        "change-this-jwt-secret-for-production-2026",
    )
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ALLOWED_ORIGINS = _parse_csv_env(
        "ANALYTICS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    )
    ENABLE_DB_SSL: bool = (
        str(os.getenv("ANALYTICS_DB_SSL", "false")).strip().lower() == "true"
    )

    def get_engine_connect_args(self):
        if self.DATABASE_URL.startswith("mysql"):
            return {"ssl": {}} if self.ENABLE_DB_SSL else {}
        return {}


settings = Settings()
