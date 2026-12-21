"""Ендпоінт для виклику збереженої процедури ЛБ №1."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..db import execute_procedure, fetch_one
from ..schemas import UpdateBestWeaponRequest

router = APIRouter(prefix="/procedures", tags=["procedures"])

_PROCEDURE = "dbo.uspUpdatePlayerBestWeapon"


@router.post("/update-best-weapon")
def update_best_weapon(
    payload: UpdateBestWeaponRequest,
    request: Request,
) -> dict[str, Any]:
    """Виконує ``dbo.uspUpdatePlayerBestWeapon`` і повертає оновленого гравця.

    ``THROW 50069`` (гравець не існує) та ``THROW 80085`` (немає зброї)
    піднімаються як ``pyodbc.Error`` і обробляються глобально (HTTP 409).
    """
    request.state.db_object = _PROCEDURE

    execute_procedure(
        "EXEC dbo.uspUpdatePlayerBestWeapon @player_id = ?",
        (payload.player_id,),
    )

    player = fetch_one(
        """
        SELECT id, name, best_weapon, created_at
        FROM dbo.player
        WHERE id = ?
        """,
        (payload.player_id,),
    )
    if player is None:  # pragma: no cover - процедура вже перевірила існування
        raise HTTPException(status_code=404, detail="Player not found")

    return {
        "player_id": player["id"],
        "best_weapon": player["best_weapon"],
        "player": player,
    }
