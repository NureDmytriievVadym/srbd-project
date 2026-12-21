# playerstats — REST/CRUD-застосунок

Застосунок на базі БД, створеної в попередніх роботах (ЛБ №1, ЛБ №2, ПЗ №3, ПЗ №4):
MS SQL Server 2022, БД `lb1` (схема ігрової статистики: `player`, `round`,
`participant`, `frag`, `participant_weapon_participant` тощо), а також
збережена процедура, скалярна й табличні функції з ЛБ №1 і тригер з ЛБ №2.

- **Back-end:** FastAPI + `pyodbc` (`ODBC Driver 18 for SQL Server`), REST/CRUD, параметризовані запити.
- **Front-end:** SvelteKit 2 / Svelte 5 (TypeScript, Vite), клієнтські сторінки з формами й обробленням помилок СУБД.

## Запуск

### Варіант 1: Docker Compose (рекомендований)

```bash
cp .env.example .env
docker compose up -d --build
```

- Front-end: http://localhost:5173
- Back-end (Swagger UI): http://localhost:8000/docs

`MSSQL_HOST=host.docker.internal` у `.env` означає підключення до вже
запущеного SQL Server (порт 1433). Якщо власного сервера немає — запустіть
повний стек із профілем `full` і виставте `MSSQL_HOST=mssql`:

```bash
docker compose --profile full up -d --build
```

Ініціалізація створить БД `lb1` (якщо її ще немає) і накладе схему, тестові
дані, процедуру, функції та тригер. Наявна БД і дані не видаляються.

### Варіант 2: локальна розробка

Потрібен встановлений `ODBC Driver 18 for SQL Server` і Node.js 20+.

```bash
pip install -r requirements.txt
MSSQL_HOST=localhost MSSQL_PASSWORD='<sa password>' uvicorn app.main:app --reload --port 8000
```

```bash
npm install
npm run dev        # http://localhost:5173
```

## Відповідність вимогам завдання

| № | Вимога | Реалізація |
| --- | --- | --- |
| 1 | Виведення таблиць; пов'язані таблиці на одній сторінці без дублювання | Сторінка гравців (таблиця `player`, аналог «Товари», CRUD) і картка гравця — він один раз + усі його раунди, фраги (аналог «продажі», кожен фраг один раз), статистика зброї, підсумки |
| 2 | Виконання процедури з параметром із застосунку | `POST /api/procedures/update-best-weapon` викликає `EXEC dbo.uspUpdatePlayerBestWeapon @player_id=?` (ЛБ №1); параметр вводиться на сторінці гравця. Процедура записує `best_weapon` у таблицю `player`. Також CRUD-додавання рядків у `frag` через `POST /api/frags` |
| 3 | Скалярна й таблична функції ЛБ №1 | `GET /api/functions/scalar/best-round/{player_id}` → `dbo.ufnGetPlayerBestRoundId`; `/api/functions/table/*` → `dbo.ufnGetPlayersOfRound`, `dbo.ufnGetParticipantFragCountOfRound`, `dbo.ufnGetPlayerFragCountOfRound` (аналог «кількість товарів у відділі» → кількість фрагів гравців раунду), `dbo.ufnGetEverySecondParticipantFragsOfRound` (ПЗ №3, з курсором) |
| 4 | Оброблення виключної ситуації на боці СУБД у підпрограмі користувача | У процедурі — `THROW 50069` («Specified player doesnt exist») і `THROW 80085` (гравець без зіграних раундів). FastAPI перехоплює `pyodbc.Error`, повертає HTTP 409 із `error.kind = "database_user_exception"`; клієнт показує повідомлення та підказку |

**Як відтворити виключення:** на сторінці гравця ввести `10001` (немає
гравця → `THROW 50069`) або `5` (гравець без зіграних раундів → `THROW 80085`)
і натиснути «Оновити». Для успішного варіанту — `2` (записує `AK-47`).

Інші помилки СУБД (порушення FK, унікальності, CHECK) повертаються з
`error.kind = "database_error"` і HTTP 400.

Автоматична перевірка всього функціоналу (CRUD, процедура, функції, обидва
`THROW`, структурована помилка FK):

```bash
python3 scripts/smoke_test.py http://localhost:8000
```

## API

Повний контракт — у [docs/API.md](docs/API.md), інтерактивна документація —
`/docs` (Swagger UI) та `/redoc` на порту 8000. Усі запити до БД
параметризовані (`?`-плейсхолдери), жодних конкатенацій SQL із введеними
користувачем значеннями.

## Ліцензія

Дивіться [LICENSE](LICENSE).
