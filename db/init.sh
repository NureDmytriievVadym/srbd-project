#!/usr/bin/env bash
# Ініціалізація БД проєкту: створити БД (якщо немає) і накласти скрипти.
# Виконується всередині контейнера з sqlcmd (образ mssql/server:2022-latest).
set -euo pipefail

SQLCMD=/opt/mssql-tools18/bin/sqlcmd
HOST="${MSSQL_HOST:-mssql}"
PORT="${MSSQL_PORT:-1433}"
USER="${MSSQL_USER:-sa}"
PASSWORD="${MSSQL_SA_PASSWORD:-${MSSQL_PASSWORD:-}}"
DB="${MSSQL_DATABASE:-lb1}"
COMMON=(-S "${HOST},${PORT}" -U "${USER}" -P "${PASSWORD}" -C -b)

echo "Waiting for SQL Server at ${HOST},${PORT}..."
for i in $(seq 1 60); do
    if "${SQLCMD}" "${COMMON[@]}" -d master -Q "SELECT 1" >/dev/null 2>&1; then
        break
    fi
    sleep 2
done

echo "Ensuring database [${DB}] exists..."
"${SQLCMD}" "${COMMON[@]}" -d master \
    -Q "IF DB_ID('${DB}') IS NULL CREATE DATABASE [${DB}];"

for script in /db/01_schema.sql /db/02_seed.sql /db/03_lab1_objects.sql /db/04_triggers.sql; do
    echo "Applying ${script}..."
    "${SQLCMD}" "${COMMON[@]}" -d "${DB}" -i "${script}"
done

echo "Database initialization finished."
