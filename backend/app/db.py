"""Тонкий шар доступу до MS SQL Server через pyodbc.

Усі запити виконуються виключно з параметрами ``?``; користувацькі значення
ніколи не вставляються в текст SQL.
"""

from __future__ import annotations

from contextlib import closing
from typing import Any, Sequence

import pyodbc

from .config import settings

Params = Sequence[Any] | None
Row = dict[str, Any]


def get_connection() -> pyodbc.Connection:
    """Відкриває нове з'єднання з БД lb1."""
    return pyodbc.connect(
        settings.connection_string,
        timeout=settings.timeout,
        autocommit=False,
    )


def fetch_all(sql: str, params: Params = None) -> list[Row]:
    """Виконує SELECT і повертає список рядків у вигляді словників."""
    return query(sql, params)[1]


def fetch_one(sql: str, params: Params = None) -> Row | None:
    """Виконує SELECT і повертає перший рядок (або ``None``)."""
    with closing(get_connection()) as conn, closing(conn.cursor()) as cursor:
        cursor.execute(sql, params or ())
        if cursor.description is None:
            return None
        columns = [column[0] for column in cursor.description]
        row = cursor.fetchone()
        return dict(zip(columns, row)) if row is not None else None


def query(sql: str, params: Params = None) -> tuple[list[str], list[Row]]:
    """Виконує SELECT і повертає ``(назви колонок, рядки-словники)``."""
    with closing(get_connection()) as conn, closing(conn.cursor()) as cursor:
        cursor.execute(sql, params or ())
        if cursor.description is None:
            return [], []
        columns = [column[0] for column in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return columns, rows


def execute(sql: str, params: Params = None) -> int:
    """Виконує INSERT/UPDATE/DELETE, комітить і повертає ``rowcount``."""
    with closing(get_connection()) as conn:
        with conn:  # commit у разі успіху, rollback у разі помилки
            with closing(conn.cursor()) as cursor:
                cursor.execute(sql, params or ())
                return cursor.rowcount


def execute_returning(sql: str, params: Params = None) -> Row | None:
    """Виконує зміну з ``OUTPUT`` і повертає перший рядок результату."""
    with closing(get_connection()) as conn:
        with conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute(sql, params or ())
                if cursor.description is None:
                    return None
                columns = [column[0] for column in cursor.description]
                row = cursor.fetchone()
                return dict(zip(columns, row)) if row is not None else None


def execute_procedure(sql: str, params: Params = None) -> None:
    """Викликає процедуру, дочитує всі result set'и та комітить зміни.

    ``THROW`` усередині процедури піднімається pyodbc під час ``execute()``
    або ``nextset()``; тут його не перехоплюємо, щоб глобальний обробник
    повернув структуровану помилку.
    """
    with closing(get_connection()) as conn:
        with conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute(sql, params or ())
                while cursor.nextset():
                    pass
