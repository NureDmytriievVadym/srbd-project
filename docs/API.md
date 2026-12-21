# Контракт REST API (обов'язковий для back-end і front-end)

Базовий URL: `http://localhost:8000`; усі шляхи мають префікс `/api`.
Формат: JSON. Дані/час повертаються як ISO-рядки (`2026-09-15T18:01:12`).
CORS: дозволити `*` (front-end звертається з `http://localhost:5173`).

База даних: MS SQL Server 2022, БД `lb1` (з лабораторної роботи №1),
доступ через `pyodbc` + `ODBC Driver 18 for SQL Server`.
Таблиці: `player`, `game_server`, `match`, `round_end_reasons`, `round`,
`participant`, `participant_weapon`, `participant_weapon_participant`, `frag`,
`frag_copy`. Об'єкти ЛБ №1: скалярна функція `dbo.ufnGetPlayerBestRoundId`,
табличні функції `dbo.ufnGetPlayersOfRound`,
`dbo.ufnGetParticipantFragCountOfRound`, `dbo.ufnGetPlayerFragCountOfRound`,
`dbo.ufnGetEverySecondParticipantFragsOfRound` (ПЗ №3, з курсором),
процедура `dbo.uspUpdatePlayerBestWeapon` (з `THROW 50069` і `THROW 80085`).

## Формат помилки від СУБД (вимога №4)

Будь-яка помилка `pyodbc` перехоплюється, з неї витягуються номер, стан,
рівень серйозності й текст повідомлення SQL Server. Відповідь (HTTP 409 для
користувацьких `THROW` з номером >= 50000, HTTP 400 для інших помилок СУБД,
наприклад порушення FK/унікальності):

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

`kind` = `database_user_exception` для номерів >= 50000, інакше
`database_error`. Для помилок валідації/відсутніх рядків — стандартні 422/404
з `detail`.

## Ендпоінти

| Метод | Шлях | Опис |
| --- | --- | --- |
| GET | `/api/health` | `{"status":"ok","database":"lb1","server":"..."}` |
| GET | `/api/players?search=&limit=100&offset=0` | `{"items":[...],"total":N}`; елемент: `{id,name,best_weapon,created_at,frag_count}` |
| GET | `/api/players/{id}` | Детальна картка (див. нижче) |
| POST | `/api/players` | `{"name":"...","best_weapon":null}` → 201, об'єкт гравця |
| PUT | `/api/players/{id}` | `{"name":"...","best_weapon":null}` → оновлений об'єкт |
| DELETE | `/api/players/{id}` | 204 |
| GET | `/api/rounds` | `{"items":[{"id","match_id","start_time","end_time","winner_team","game_map","gamemode"}]}` |
| GET | `/api/participants?round_id=` | `{"items":[{"id","player_id","round_id","score","ingame_time_seconds","team","is_winner"}]}` |
| GET | `/api/frags` | `{"items":[...]}`, елемент: `{id,round_id,killer_id,victim_id,weapon,time,killer_name,victim_name}` |
| POST | `/api/frags` | `{"round_id":1,"killer_id":2,"victim_id":3,"weapon":"AK-47","time":null}` → 201 |
| PUT | `/api/frags/{id}` | ті самі поля → оновлений рядок |
| DELETE | `/api/frags/{id}` | 204 |
| POST | `/api/procedures/update-best-weapon` | `{"player_id":2}` → `EXEC dbo.uspUpdatePlayerBestWeapon @player_id=?`; відповідь `{"player_id":2,"best_weapon":"AK-47","player":{...}}` |
| GET | `/api/functions/scalar/best-round/{player_id}` | `SELECT dbo.ufnGetPlayerBestRoundId(?)` → `{"function":"dbo.ufnGetPlayerBestRoundId","player_id":1,"best_round_id":1}` |
| GET | `/api/functions/table/players-of-round?round_id=1` | `SELECT * FROM dbo.ufnGetPlayersOfRound(?)` |
| GET | `/api/functions/table/player-frag-count?round_id=1` | `SELECT * FROM dbo.ufnGetPlayerFragCountOfRound(?)` |
| GET | `/api/functions/table/participant-frag-count?round_id=1` | `SELECT * FROM dbo.ufnGetParticipantFragCountOfRound(?)` |
| GET | `/api/functions/table/every-second-participant-frags?round_id=1` | `SELECT * FROM dbo.ufnGetEverySecondParticipantFragsOfRound(?)` |

Усі табличні функції повертають `{"function":"dbo.NAME","round_id":N,"rows":[...],"columns":["..."]}`.

`GET /api/players/{id}` — пов'язані таблиці на одній сторінці без дублювання
(аналог «детальна інформація про товар + усі його продажі»):

```json
{
  "player": {"id":1,"name":"Alice","best_weapon":null,"created_at":"..."},
  "rounds": [{"id":1,"match_id":1,"start_time":"...","end_time":"...","winner_team":"T","score":8,"team":"CT","is_winner":false,"frag_count":2}],
  "frags": [{"id":3,"round_id":1,"killer_id":2,"victim_id":1,"weapon":"AK-47","time":"...","role":"victim","killer_name":"Bob","victim_name":"Alice"}],
  "weapon_stats": [{"weapon":"AK-47","hits":4,"damage_dealt":87}],
  "totals": {"kills":2,"deaths":1,"rounds":2}
}
```

`role` = `kill` якщо гравець був `killer_id`, `death` якщо `victim_id`; фраг
потрапляє до списку один раз (якщо обидві ролі — `kill`).

## Коди стану

200/201/204 — успіх; 404 — не знайдено; 409 — користувацьке виключення СУБД;
400 — інша помилка СУБД; 422 — помилка валідації тіла запиту.
