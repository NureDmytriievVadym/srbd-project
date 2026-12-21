# playerstats · Front-end

Клієнтський застосунок на **SvelteKit 2 + Svelte 5 + TypeScript + Vite** для REST API
FastAPI (`docs/API.md`) та бази даних `lb1` на MS SQL Server 2022.

## Що реалізовано

- **Гравці** — таблиця `player` з пошуком, створенням, inline-редагуванням і
  видаленням, перехід до картки гравця.
- **Картка гравця** — одна картка без дублювання + усі пов'язані дані на одній
  сторінці: раунди, статистика зброї, єдиний список фрагів із роллю
  «вбивство/смерть», підсумки та стрічка фрагів за раундами.
- **Найкраща зброя** — форма з `player_id`, що викликає
  `dbo.uspUpdatePlayerBestWeapon`; успіх оновлює картку, а `THROW 50069` /
  `THROW 80085` показуються у клієнті повідомленням із короткою підказкою.
- **Функції БД** — найкращий раунд гравця та чотири табличні функції за
  раундом (зокрема функція з курсором із ПЗ №3); таблиця результатів
  будується динамічно, назви колонок подаються людськими підписами.
- **Фраги** — CRUD із вибором учасників лише з обраного раунду; помилки
  СУБД відображаються через `ErrorBanner`.

## Вимоги

- Node.js 20+ (рекомендовано 22/24)
- Запущений back-end FastAPI на `http://localhost:8000`

## Запуск

```bash
npm install
npm run dev
```

Відкрийте <http://localhost:5173>. Застосунок працює в режимі SPA
(`ssr = false`), тому всі запити до API виконуються в браузері.

### Адреса API

За замовчуванням використовується `http://localhost:8000`. Перевизначити можна
змінною середовища:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000 npm run dev
```

або файлом `.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Перевірка та збірка

```bash
npm run check   # svelte-kit sync + svelte-check (TypeScript + Svelte)
npm run build   # production-збірка Vite
npm run preview # локальний перегляд збірки
```

## Docker

```bash
docker compose up -d --build frontend
```

Контейнер відкриває порт `5173`. URL API передається через
`VITE_API_BASE_URL` (див. `docker-compose.yml`).

## Обробка помилок СУБД

Back-end повертає для користувацьких `THROW` (номер ≥ 50000) HTTP 409 із полем
`error`:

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

`ApiError` зберігає `status`, `message` (з `detail`) і структурований `error`.
Клієнт показує лише текст помилки та коротку підказку для відомих кодів; код,
стан, рівень і назва процедури лишаються в JSON для налагодження і в
інтерфейс не виводяться.
