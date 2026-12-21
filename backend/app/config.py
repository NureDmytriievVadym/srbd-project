"""Налаштування застосунку, що читаються зі змінних середовища."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env(name: str, default: str) -> str:
    """Повертає непорожнє значення змінної середовища або ``default``."""
    value = os.getenv(name)
    return value.strip() if value and value.strip() else default


def _int_env(name: str, default: int) -> int:
    """Читає цілочисельну змінну середовища, не падаючи на некоректному значенні."""
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _odbc_value(value: str) -> str:
    """Екранує значення для ODBC connection string (дужки/крапки з комою)."""
    if any(char in value for char in ";{}"):
        return "{" + value.replace("}", "}}") + "}"
    return value


@dataclass(frozen=True, slots=True)
class Settings:
    """Параметри підключення до MS SQL Server."""

    host: str
    port: int
    user: str
    password: str
    database: str
    driver: str
    timeout: int = 5

    @property
    def connection_string(self) -> str:
        """Формує рядок підключення для pyodbc / ODBC Driver 18."""
        parts = [
            f"DRIVER={{{self.driver}}}",
            f"SERVER={_odbc_value(self.host)},{self.port}",
            f"DATABASE={_odbc_value(self.database)}",
            f"UID={_odbc_value(self.user)}",
            f"PWD={_odbc_value(self.password)}",
            "TrustServerCertificate=yes",
            "Encrypt=no",
            f"Connection Timeout={self.timeout}",
        ]
        return ";".join(parts) + ";"


# Пароль не обрізаємо: пробіли можуть бути його частиною.
_PASSWORD = os.getenv("MSSQL_PASSWORD") or os.getenv("MSSQL_SA_PASSWORD") or ""

settings = Settings(
    host=_env("MSSQL_HOST", "localhost"),
    port=_int_env("MSSQL_PORT", 1433),
    user=_env("MSSQL_USER", "sa"),
    password=_PASSWORD,
    database=_env("MSSQL_DATABASE", "lb1"),
    driver=_env("MSSQL_DRIVER", "ODBC Driver 18 for SQL Server"),
    timeout=_int_env("MSSQL_CONNECT_TIMEOUT", 5),
)
