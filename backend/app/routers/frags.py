"""Ендпоінти для фрагів: список і CRUD."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Response

from ..db import execute, execute_returning, fetch_all, fetch_one
from ..schemas import FragCreate, FragUpdate

router = APIRouter(prefix="/frags", tags=["frags"])

_FRAG_SELECT = """
SELECT f.id,
       f.round_id,
       f.killer_id,
       f.victim_id,
       f.weapon,
       f.[time],
       killer_player.name AS killer_name,
       victim_player.name AS victim_name
FROM dbo.frag AS f
LEFT JOIN dbo.participant AS kp
       ON kp.id = f.killer_id
      AND kp.round_id = f.round_id
LEFT JOIN dbo.player AS killer_player ON killer_player.id = kp.player_id
LEFT JOIN dbo.participant AS vp
       ON vp.id = f.victim_id
      AND vp.round_id = f.round_id
LEFT JOIN dbo.player AS victim_player ON victim_player.id = vp.player_id
"""


def _get_frag(frag_id: int) -> dict[str, Any]:
    """Повертає фраг із іменами учасників або піднімає 404."""
    frag = fetch_one(_FRAG_SELECT + " WHERE f.id = ?", (frag_id,))
    if frag is None:
        raise HTTPException(status_code=404, detail="Frag not found")
    return frag


@router.get("")
def list_frags() -> dict[str, list[dict[str, Any]]]:
    """Повертає всі фраги з іменами вбивці та жертви."""
    return {"items": fetch_all(_FRAG_SELECT + " ORDER BY f.id")}


@router.post("", status_code=201)
def create_frag(payload: FragCreate) -> dict[str, Any]:
    """Створює фраг; порожній ``time`` означає ``GETDATE()`` у БД."""
    created = execute_returning(
        """
        INSERT INTO dbo.frag (round_id, killer_id, victim_id, weapon, [time])
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, ?, COALESCE(?, GETDATE()))
        """,
        (
            payload.round_id,
            payload.killer_id,
            payload.victim_id,
            payload.weapon,
            payload.time,
        ),
    )
    if created is None:  # pragma: no cover - OUTPUT завжди повертає рядок
        raise HTTPException(status_code=500, detail="Frag was not created")
    return _get_frag(int(created["id"]))


@router.put("/{frag_id}")
def update_frag(frag_id: int, payload: FragUpdate) -> dict[str, Any]:
    """Оновлює всі поля фрагу; ``time=None`` зберігає поточний час."""
    updated = execute_returning(
        """
        UPDATE dbo.frag
        SET round_id = ?,
            killer_id = ?,
            victim_id = ?,
            weapon = ?,
            [time] = COALESCE(?, [time])
        OUTPUT INSERTED.id
        WHERE id = ?
        """,
        (
            payload.round_id,
            payload.killer_id,
            payload.victim_id,
            payload.weapon,
            payload.time,
            frag_id,
        ),
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Frag not found")
    return _get_frag(frag_id)


@router.delete("/{frag_id}", status_code=204)
def delete_frag(frag_id: int) -> Response:
    """Видаляє фраг (тригер ЛБ №2 може скопіювати кожен другий у frag_copy)."""
    if execute("DELETE FROM dbo.frag WHERE id = ?", (frag_id,)) == 0:
        raise HTTPException(status_code=404, detail="Frag not found")
    return Response(status_code=204)
