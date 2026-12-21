"""Розбір помилок pyodbc і формування структурованої відповіді API.

Приклад повідомлення драйвера::

    [42000] [Microsoft][ODBC Driver 18 for SQL Server][SQL Server]
    Specified player doesnt exist (50069) (SQLExecDirectW)

З нього витягуються SQL Server error number (50069), стан, рівень
серйозності та «чистий» текст без службових суфіксів ODBC.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

_SQL_SERVER_MARKER = "[SQL Server]"
_ERROR_NUMBER_RE = re.compile(r"\((\d{3,6})\)")
_DRIVER_SUFFIX_RE = re.compile(r"\s*\(\d+\)\s*\(SQL[A-Za-z]*\)\s*$")
_NUMBER_SUFFIX_RE = re.compile(r"\s*\(\d+\)\s*$")
_META_RE = re.compile(r"Msg\s+(\d+),\s+Level\s+(\d+),\s+State\s+(\d+)")

# Назви об'єктів БД для поля "procedure" у відповіді про помилку.
_PATH_OBJECTS: tuple[tuple[str, str], ...] = (
    ("/api/procedures/update-best-weapon", "dbo.uspUpdatePlayerBestWeapon"),
    ("/api/functions/scalar/best-round", "dbo.ufnGetPlayerBestRoundId"),
    ("/api/functions/table/players-of-round", "dbo.ufnGetPlayersOfRound"),
    ("/api/functions/table/player-frag-count", "dbo.ufnGetPlayerFragCountOfRound"),
    (
        "/api/functions/table/participant-frag-count",
        "dbo.ufnGetParticipantFragCountOfRound",
    ),
    (
        "/api/functions/table/every-second-participant-frags",
        "dbo.ufnGetEverySecondParticipantFragsOfRound",
    ),
    ("/api/frags", "dbo.frag"),
    ("/api/participants", "dbo.participant"),
    ("/api/rounds", "dbo.round"),
    ("/api/players", "dbo.player"),
)


def infer_db_object(path: str) -> str:
    """Визначає об'єкт БД за шляхом запиту (для поля ``procedure``)."""
    for prefix, obj in _PATH_OBJECTS:
        if path.startswith(prefix):
            return obj
    return "dbo.lb1"


@dataclass(frozen=True, slots=True)
class DBError:
    """Розібрана помилка СУБД."""

    kind: str
    code: int
    state: int
    severity: int
    message: str
    procedure: str

    def as_error_object(self) -> dict[str, Any]:
        """Повертає вкладений об'єкт ``error`` для JSON-відповіді."""
        return {
            "kind": self.kind,
            "code": self.code,
            "state": self.state,
            "severity": self.severity,
            "message": self.message,
            "procedure": self.procedure,
        }


def _clean_message(raw: str) -> tuple[str, int | None]:
    """Витягує текст повідомлення та номер помилки SQL Server."""
    message = raw
    marker_index = message.rfind(_SQL_SERVER_MARKER)
    if marker_index != -1:
        message = message[marker_index + len(_SQL_SERVER_MARKER) :]

    numbers = _ERROR_NUMBER_RE.findall(message)
    code = int(numbers[-1]) if numbers else None

    # Прибираємо хвости виду "(50069) (SQLExecDirectW)" / "(547)".
    for _ in range(2):
        message = _DRIVER_SUFFIX_RE.sub("", message)
        message = _NUMBER_SUFFIX_RE.sub("", message)

    return message.strip(), code


def parse_pyodbc_error(exc: BaseException, procedure: str) -> DBError:
    """Розбирає ``pyodbc.Error`` у :class:`DBError`.

    ``args[0]`` зазвичай містить SQLSTATE, ``args[1]`` — текст від драйвера.
    Якщо номер помилки не знайдено, використовується чисельний SQLSTATE,
    а як останній засіб — 0 (трактується як звичайна помилка БД).
    """
    args = tuple(getattr(exc, "args", ()))
    sqlstate = str(args[0]).strip() if args else ""
    raw = " ".join(str(arg) for arg in args[1:]) if len(args) > 1 else str(exc)

    message, code = _clean_message(raw)
    meta = _META_RE.search(raw)
    meta_code = int(meta.group(1)) if meta else None

    if code is None:
        code = meta_code
    if code is None and sqlstate.isdigit():
        code = int(sqlstate)
    if code is None:
        code = 0

    if meta is not None:
        severity = int(meta.group(2))
        state = int(meta.group(3))
    else:
        severity = 16
        state = 1

    if code >= 50000:
        kind = "database_user_exception"
        severity = 16  # THROW завжди піднімає рівень 16
    else:
        kind = "database_error"

    if not message:
        message = str(exc).strip() or "Database error"

    return DBError(
        kind=kind,
        code=code,
        state=max(state, 0),
        severity=max(severity, 0),
        message=message,
        procedure=procedure,
    )
