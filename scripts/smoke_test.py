#!/usr/bin/env python3
"""Перевірка всього функціоналу застосунку через REST API.

Запуск: python3 scripts/smoke_test.py [http://localhost:8000]
Використовує лише стандартну бібліотеку Python.
"""
import json
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
PASSED = []
FAILED = []


def call(method, path, body=None, expect=200):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status, raw = resp.status, resp.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    data = json.loads(raw) if raw else None
    ok = status == expect
    (PASSED if ok else FAILED).append(f"{method} {path} -> {status} (очікувався {expect})")
    if not ok:
        print("  тіло:", data)
    return status, data


def check(name, condition, detail=""):
    (PASSED if condition else FAILED).append(f"{name}: {detail or ''}")


print(f"Перевірка API {BASE}\n")

status, health = call("GET", "/api/health")
check("health", status == 200 and health.get("status") == "ok", str(health))

status, players = call("GET", "/api/players")
check("список гравців", status == 200 and players.get("total", 0) > 0, f"total={players.get('total')}")
status, found = call("GET", "/api/players?search=Alice")
check("пошук", status == 200 and len(found.get("items", [])) == 1)

status, detail = call("GET", "/api/players/1")
check(
    "детальна картка (пов'язані таблиці на одній сторінці)",
    status == 200 and detail.get("player", {}).get("name") == "Alice"
    and isinstance(detail.get("frags"), list) and isinstance(detail.get("rounds"), list)
    and isinstance(detail.get("weapon_stats"), list)
    and "totals" in detail,
    f"frags={len(detail.get('frags', []))}, rounds={len(detail.get('rounds', []))}",
)
ids = [f["id"] for f in detail.get("frags", [])]
check("фраги без дублювання", len(ids) == len(set(ids)))

status, rounds = call("GET", "/api/rounds")
check("довідник раундів", status == 200 and len(rounds.get("items", [])) > 0)
status, parts = call("GET", "/api/participants?round_id=1")
check("довідник учасників", status == 200 and len(parts.get("items", [])) > 0)
status, frags = call("GET", "/api/frags")
check("список фрагів", status == 200 and len(frags.get("items", [])) > 0)

# CRUD гравця
status, created = call("POST", "/api/players", {"name": "SmokeTest Player"}, 201)
pid = created.get("id") if status == 201 else None
check("створення гравця", pid is not None, f"id={pid}")
if pid:
    status, updated = call("PUT", f"/api/players/{pid}", {"name": "SmokeTest Renamed", "best_weapon": "AK-47"})
    check("редагування гравця", status == 200 and updated.get("name") == "SmokeTest Renamed")
    call("DELETE", f"/api/players/{pid}", expect=204)
    check("видалення гравця", True)
    check("видалений гравець недоступний", call("GET", f"/api/players/{pid}", expect=404)[0] == 404)

# CRUD фрагу
new_frag = {"round_id": 1, "killer_id": 2, "victim_id": 3, "weapon": "Deagle"}
status, frag = call("POST", "/api/frags", new_frag, 201)
fid = frag.get("id") if status == 201 else None
check("створення фрагу", fid is not None, f"id={fid}")
if fid:
    status, _ = call("PUT", f"/api/frags/{fid}", {**new_frag, "weapon": "USP-S"})
    check("редагування фрагу", status == 200)
    call("DELETE", f"/api/frags/{fid}", expect=204)
    check("видалення фрагу", True)

# Помилка СУБД (порушення FK) у структурованому вигляді
status, err = call("POST", "/api/frags", {**new_frag, "victim_id": 999999}, 400)
check(
    "структурована помилка СУБД (FK)",
    status == 400 and err.get("error", {}).get("kind") == "database_error",
    str(err.get("error")),
)

# Вимога №2: процедура з параметром
status, ok = call("POST", "/api/procedures/update-best-weapon", {"player_id": 2})
check("EXEC uspUpdatePlayerBestWeapon", status == 200 and bool(ok.get("best_weapon")), str(ok))

# Вимога №4: користувацькі виключення СУБД з підпрограми користувача
for player_id, code in ((10001, 50069), (5, 80085)):
    status, err = call("POST", "/api/procedures/update-best-weapon", {"player_id": player_id}, 409)
    info = err.get("error", {}) if err else {}
    check(
        f"THROW {code} -> 409 database_user_exception",
        status == 409 and info.get("kind") == "database_user_exception" and info.get("code") == code
        and "uspUpdatePlayerBestWeapon" in info.get("procedure", ""),
        str(info),
    )

# Вимога №3: скалярна та табличні функції ЛБ №1
status, scalar = call("GET", "/api/functions/scalar/best-round/1")
check(
    "скалярна ufnGetPlayerBestRoundId",
    status == 200 and scalar.get("function") == "dbo.ufnGetPlayerBestRoundId"
    and isinstance(scalar.get("best_round_id"), int),
    str(scalar),
)
for path, fname in (
    ("players-of-round", "dbo.ufnGetPlayersOfRound"),
    ("player-frag-count", "dbo.ufnGetPlayerFragCountOfRound"),
    ("participant-frag-count", "dbo.ufnGetParticipantFragCountOfRound"),
    ("every-second-participant-frags", "dbo.ufnGetEverySecondParticipantFragsOfRound"),
):
    status, res = call("GET", f"/api/functions/table/{path}?round_id=1")
    check(
        f"таблична {fname}",
        status == 200 and res.get("function") == fname and isinstance(res.get("rows"), list)
        and isinstance(res.get("columns"), list),
        f"rows={len(res.get('rows', []))}",
    )

print("\n--- Результати ---")
for line in PASSED:
    print("PASS", line)
for line in FAILED:
    print("FAIL", line)
print(f"\nРазом: {len(PASSED)} успішно, {len(FAILED)} невдалих")
sys.exit(1 if FAILED else 0)
