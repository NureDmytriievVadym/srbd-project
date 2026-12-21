"""Ендпоінти для раундів і учасників раундів."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query

from ..db import fetch_all

router = APIRouter(tags=["rounds"])


@router.get("/rounds")
def list_rounds() -> dict[str, list[dict[str, Any]]]:
    """Повертає всі раунди разом з мапою та режимом матчу."""
    items = fetch_all(
        """
        SELECT r.id,
               r.match_id,
               r.start_time,
               r.end_time,
               r.winner_team,
               m.game_map,
               m.gamemode
        FROM dbo.round AS r
        JOIN dbo.[match] AS m ON m.id = r.match_id
        ORDER BY r.id
        """
    )
    return {"items": items}


@router.get("/participants")
def list_participants(
    round_id: int | None = Query(default=None, ge=1),
) -> dict[str, list[dict[str, Any]]]:
    """Повертає учасників усіх раундів або лише вказаного раунду."""
    if round_id is None:
        items = fetch_all(
            """
            SELECT id, player_id, round_id, score, ingame_time_seconds,
                   team, is_winner
            FROM dbo.participant
            ORDER BY id
            """
        )
    else:
        items = fetch_all(
            """
            SELECT id, player_id, round_id, score, ingame_time_seconds,
                   team, is_winner
            FROM dbo.participant
            WHERE round_id = ?
            ORDER BY id
            """,
            (round_id,),
        )
    return {"items": items}
