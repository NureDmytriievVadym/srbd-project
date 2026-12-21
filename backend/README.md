# playerstats · Back-end (FastAPI + pyodbc)

REST API до БД `lb1` (MS SQL Server 2022). Контракт ендпоінтів —
[`../docs/API.md`](../docs/API.md).

Реалізовано: підключення через pyodbc з `?`-параметрами, розбір `pyodbc.Error`
у структуровану відповідь, CRUD для гравців і фрагів, виклик збереженої
процедури, скалярна та табличні функції, CORS для клієнта.

## Змінні середовища

| Змінна | Типове значення | Опис |
| --- | --- | --- |
| `MSSQL_HOST` | `localhost` | хост SQL Server |
| `MSSQL_PORT` | `1433` | порт |
| `MSSQL_USER` | `sa` | користувач |
| `MSSQL_PASSWORD` | — | пароль (для локального запуску також читається `MSSQL_SA_PASSWORD`) |
| `MSSQL_DATABASE` | `lb1` | назва БД |
| `MSSQL_DRIVER` | `ODBC Driver 18 for SQL Server` | ODBC-драйвер |
| `MSSQL_CONNECT_TIMEOUT` | `5` | таймаут підключення, с |

## Локальний запуск

Потрібен встановлений Microsoft ODBC Driver 18 for SQL Server.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export MSSQL_HOST=localhost
export MSSQL_PASSWORD='<пароль sa>'
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Swagger UI: <http://localhost:8000/docs>.

## Запуск у Docker

```bash
cp .env.example .env
docker compose --profile full up -d --build
```

Стек піднімає SQL Server, ініціалізацію БД, back-end і front-end.

## Формат помилок СУБД

Будь-яка `pyodbc.Error` перехоплюється глобально:

- номер SQL Server `>= 50000` (користувацький `THROW`) → **409**,
  `error.kind = "database_user_exception"`;
- інші помилки (FK, UNIQUE, CHECK) → **400**, `error.kind = "database_error"`.

```json
{
  "detail": "Specified player doesnt exist",
  "error": {
    "kind": "database_user_exception",
    "code": 50069,
    "state": 1,
    "severity": 16,
    "message": "Specified player doesnt exist",
    "procedure": "dbo.uspUpdatePlayerBestWeapon"
  }
}
```

Перевірка: `POST /api/procedures/update-best-weapon` з `{"player_id": 10001}`
дає 409 / `50069`, а з `{"player_id": 5}` (гравець без раундів) — 409 / `80085`.
