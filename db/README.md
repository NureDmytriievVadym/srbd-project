# SQL-скрипти БД проєкту

Скрипти відтворюють БД, створену на попередніх роботах, у MS SQL Server 2022
(БД `lb1`). Усі вони ідемпотентні: існуючі таблиці не видаляються, дані не
перезаписуються, а програмні об'єкти створюються через `CREATE OR ALTER`.

| Файл | Звідки | Вміст |
| --- | --- | --- |
| `01_schema.sql` | ЛБ №1, ПЗ №3, ЛБ №2, ПЗ №4 | 10 таблиць: `player`, `game_server`, `match`, `round_end_reasons`, `round`, `participant`, `participant_weapon`, `participant_weapon_participant`, `frag`, `frag_copy` |
| `02_seed.sql` | попередні роботи | 2–8 тестових рядків на таблицю; виконується тільки якщо `player` порожня |
| `03_lab1_objects.sql` | ЛБ №1, ПЗ №3 | `uspUpdatePlayerBestWeapon` (з `THROW 50069`, `THROW 80085`), скалярна `ufnGetPlayerBestRoundId`, табличні `ufnGetPlayersOfRound`, `ufnGetParticipantFragCountOfRound`, `ufnGetPlayerFragCountOfRound`, `ufnGetEverySecondParticipantFragsOfRound` (з курсором) |
| `04_triggers.sql` | ЛБ №2 | `frag_DELETE_Copy` — копіює кожен другий видалений frag у `frag_copy` |
| `init.sh` | ЛБ №3 | чекає на SQL Server, створює БД за потреби, послідовно накладає 4 скрипти через `sqlcmd` |

Запуск вручну (на хості зі встановленим `sqlcmd`):

```bash
for f in 01_schema.sql 02_seed.sql 03_lab1_objects.sql 04_triggers.sql; do
    sqlcmd -S localhost,1433 -U sa -P '<password>' -C -d lb1 -i "$f"
done
```

У Docker Compose це робить сервіс `db-init` перед стартом back-end.
На SELinux-системах (Fedora) для bind-mount обов'язковий суфікс `:z` —
він уже вказаний у `docker-compose.yml`.
