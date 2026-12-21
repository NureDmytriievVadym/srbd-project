"""Ендпоінти для гравців: список, детальна картка та CRUD."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Response

from ..db import execute, execute_returning, fetch_all, fetch_one
from ..schemas import PlayerCreate, PlayerUpdate

router = APIRouter(prefix="/players", tags=["players"])

_PLAYER_LIST_SQL = """
SELECT p.id,
       p.name,
       p.best_weapon,
       p.created_at,
       (
           SELECT COUNT(DISTINCT f.id)
           FROM dbo.frag AS f
           JOIN dbo.participant AS part
             ON part.id = f.killer_id
            AND part.round_id = f.round_id
           WHERE part.player_id = p.id
       ) AS frag_count
FROM dbo.player AS p
"""

_PLAYER_FIELDS_SQL = """
SELECT id, name, best_weapon, created_at
FROM dbo.player
WHERE id = ?
"""


def _get_player(player_id: int) -> dict[str, Any]:
    """Повертає гравця або піднімає 404."""
    player = fetch_one(_PLAYER_FIELDS_SQL, (player_id,))
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.get("")
def list_players(
    search: str | None = Query(default=None, max_length=64),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    """Список гравців із пошуком за іменем (LIKE) і пагінацією."""
    where = ""
    params: list[Any] = []
    if search:
        where = " WHERE p.name LIKE ?"
        params.append(f"%{search}%")

    total_row = fetch_one(
        f"SELECT COUNT(*) AS total FROM dbo.player AS p{where}", params
    )
    total = int(total_row["total"]) if total_row else 0

    rows = fetch_all(
        _PLAYER_LIST_SQL
        + where
        + " ORDER BY p.id OFFSET ? ROWS FETCH NEXT ? ROWS ONLY",
        [*params, offset, limit],
    )
    return {"items": rows, "total": total}


@router.get("/{player_id}")
def get_player(player_id: int) -> dict[str, Any]:
    """Детальна картка гравця: раунди, фраги, зброя та підсумки."""
    player = _get_player(player_id)

    rounds = fetch_all(
        """
        SELECT r.id,
               r.match_id,
               r.start_time,
               r.end_time,
               r.winner_team,
               part.score,
               part.team,
               part.is_winner,
               (
                   SELECT COUNT(*)
                   FROM dbo.frag AS f
                   WHERE f.killer_id = part.id
                     AND f.round_id = r.id
               ) AS frag_count
        FROM dbo.participant AS part
        JOIN dbo.round AS r ON r.id = part.round_id
        JOIN dbo.[match] AS m ON m.id = r.match_id
        WHERE part.player_id = ?
        ORDER BY r.id
        """,
        (player_id,),
    )

    frags = fetch_all(
        """
        SELECT DISTINCT
               f.id,
               f.round_id,
               f.killer_id,
               f.victim_id,
               f.weapon,
               f.[time],
               CASE WHEN kp.player_id = ? THEN 'kill' ELSE 'death' END AS role,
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
        WHERE kp.player_id = ? OR vp.player_id = ?
        ORDER BY f.id
        """,
        (player_id, player_id, player_id),
    )

    weapon_stats = fetch_all(
        """
        SELECT pwp.weapon,
               SUM(pwp.hits) AS hits,
               SUM(pwp.damage_dealt) AS damage_dealt
        FROM dbo.participant_weapon_participant AS pwp
        JOIN dbo.participant AS part
          ON part.id = pwp.shooter_id
         AND part.round_id = pwp.round_id
        WHERE part.player_id = ?
        GROUP BY pwp.weapon
        ORDER BY SUM(pwp.damage_dealt) DESC, pwp.weapon
        """,
        (player_id,),
    )

    totals_row = fetch_one(
        """
        SELECT
        (
            SELECT COUNT(*)
            FROM dbo.frag AS f
            JOIN dbo.participant AS kp
              ON kp.id = f.killer_id
             AND kp.round_id = f.round_id
            WHERE kp.player_id = ?
        ) AS kills,
        (
            SELECT COUNT(*)
            FROM dbo.frag AS f
            JOIN dbo.participant AS vp
              ON vp.id = f.victim_id
             AND vp.round_id = f.round_id
            WHERE vp.player_id = ?
        ) AS deaths,
        (
            SELECT COUNT(DISTINCT part.round_id)
            FROM dbo.participant AS part
            WHERE part.player_id = ?
        ) AS rounds
        """,
        (player_id, player_id, player_id),
    )
    totals = {
        "kills": int(totals_row["kills"]) if totals_row else 0,
        "deaths": int(totals_row["deaths"]) if totals_row else 0,
        "rounds": int(totals_row["rounds"]) if totals_row else 0,
    }

    return {
        "player": player,
        "rounds": rounds,
        "frags": frags,
        "weapon_stats": weapon_stats,
        "totals": totals,
    }


@router.post("", status_code=201)
def create_player(payload: PlayerCreate) -> dict[str, Any]:
    """Створює гравця та повертає створений рядок."""
    created = execute_returning(
        """
        INSERT INTO dbo.player (name, best_weapon)
        OUTPUT INSERTED.id, INSERTED.name, INSERTED.best_weapon, INSERTED.created_at
        VALUES (?, ?)
        """,
        (payload.name, payload.best_weapon),
    )
    if created is None:  # pragma: no cover - OUTPUT завжди повертає рядок
        raise HTTPException(status_code=500, detail="Player was not created")
    return created


@router.put("/{player_id}")
def update_player(player_id: int, payload: PlayerUpdate) -> dict[str, Any]:
    """Оновлює ім'я та/або улюблену зброю гравця."""
    updated = execute_returning(
        """
        UPDATE dbo.player
        SET name = ?, best_weapon = ?
        OUTPUT INSERTED.id, INSERTED.name, INSERTED.best_weapon, INSERTED.created_at
        WHERE id = ?
        """,
        (payload.name, payload.best_weapon, player_id),
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return updated


@router.delete("/{player_id}", status_code=204)
def delete_player(player_id: int) -> Response:
    """Видаляє гравця (пов'язані FK налаштовані на SET NULL)."""
    if execute("DELETE FROM dbo.player WHERE id = ?", (player_id,)) == 0:
        raise HTTPException(status_code=404, detail="Player not found")
    return Response(status_code=204)
