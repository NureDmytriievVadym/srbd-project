"""Ендпоінти для скалярної та табличних функцій ЛБ №1."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query

from ..db import fetch_one, query

router = APIRouter(prefix="/functions", tags=["functions"])

_BEST_ROUND_FUNCTION = "dbo.ufnGetPlayerBestRoundId"


@router.get("/scalar/best-round/{player_id}")
def get_best_round(player_id: int) -> dict[str, Any]:
    """Повертає id найкращого раунду гравця (або -1, якщо раундів немає)."""
    row = fetch_one(
        "SELECT dbo.ufnGetPlayerBestRoundId(?) AS best_round_id",
        (player_id,),
    )
    return {
        "function": _BEST_ROUND_FUNCTION,
        "player_id": player_id,
        "best_round_id": int(row["best_round_id"]) if row else -1,
    }


def _table_function(function: str, round_id: int) -> dict[str, Any]:
    """Виконує табличну функцію та повертає рядки й назви колонок."""
    columns, rows = query(f"SELECT * FROM {function}(?)", (round_id,))
    return {
        "function": function,
        "round_id": round_id,
        "rows": rows,
        "columns": columns,
    }


@router.get("/table/players-of-round")
def players_of_round(round_id: int = Query(..., ge=1)) -> dict[str, Any]:
    """Гравці вказаного раунду (``dbo.ufnGetPlayersOfRound``)."""
    return _table_function("dbo.ufnGetPlayersOfRound", round_id)


@router.get("/table/player-frag-count")
def player_frag_count(round_id: int = Query(..., ge=1)) -> dict[str, Any]:
    """Гравці раунду та кількість їхніх фрагів."""
    return _table_function("dbo.ufnGetPlayerFragCountOfRound", round_id)


@router.get("/table/participant-frag-count")
def participant_frag_count(round_id: int = Query(..., ge=1)) -> dict[str, Any]:
    """Кількість фрагів кожного учасника раунду."""
    return _table_function("dbo.ufnGetParticipantFragCountOfRound", round_id)


@router.get("/table/every-second-participant-frags")
def every_second_participant_frags(
    round_id: int = Query(..., ge=1),
) -> dict[str, Any]:
    """Фраги кожного другого учасника раунду (функція з курсором)."""
    return _table_function("dbo.ufnGetEverySecondParticipantFragsOfRound", round_id)
