"""Ендпоінти для перевірки стану сервісу та БД."""

from __future__ import annotations

from fastapi import APIRouter

from ..db import fetch_one

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Перевіряє доступність БД і повертає її назву та ім'я сервера."""
    row = fetch_one(
        "SELECT DB_NAME() AS db_name, @@SERVERNAME AS server_name"
    )
    if row is None:  # pragma: no cover - SELECT завжди повертає рядок
        return {"status": "error", "database": "", "server": ""}
    return {
        "status": "ok",
        "database": str(row["db_name"]),
        "server": str(row["server_name"]),
    }
