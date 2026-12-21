"""Точка входу FastAPI-застосунку.

Запуск: ``uvicorn app.main:app --host 0.0.0.0 --port 8000``.
"""

from __future__ import annotations

import pyodbc
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .errors import infer_db_object, parse_pyodbc_error
from .routers import frags, functions, health, players, procedures, rounds

app = FastAPI(
    title="Player Stats API",
    description="REST API над БД lb1 (MS SQL Server 2022) для ЛБ №3.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(pyodbc.Error)
async def handle_pyodbc_error(request: Request, exc: pyodbc.Error) -> JSONResponse:
    """Глобально перетворює будь-яку помилку pyodbc у структурований JSON.

    HTTP 409 для користувацьких ``THROW`` (номер >= 50000), HTTP 400 для
    решти помилок СУБД (FK, UNIQUE, CHECK тощо).
    """
    procedure = getattr(request.state, "db_object", None) or infer_db_object(
        request.url.path
    )
    error = parse_pyodbc_error(exc, procedure)
    status_code = 409 if error.kind == "database_user_exception" else 400
    return JSONResponse(
        status_code=status_code,
        content={"detail": error.message, "error": error.as_error_object()},
    )


app.include_router(health.router, prefix="/api")
app.include_router(players.router, prefix="/api")
app.include_router(rounds.router, prefix="/api")
app.include_router(frags.router, prefix="/api")
app.include_router(functions.router, prefix="/api")
app.include_router(procedures.router, prefix="/api")
