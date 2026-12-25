# Phase 1 – Project Foundation: Validation

**Status:** Passed on 2026-12-25

Phase 1 is ready for review only when every check below passes. These commands work only after the corresponding group in `plan.md` has been implemented.

## Notes for Windows PowerShell

- Run commands from the repository root unless a check says otherwise.
- Use `npm.cmd` instead of `npm`. PowerShell's default security setting can block the `npm` script.
- Call Python through `.\.venv\Scripts\python.exe`. The virtual environment then does not need to be activated, which the same setting can also block.
- Use `curl.exe` instead of `curl`. In Windows PowerShell, `curl` is a different command.
- The database commands assume the example user and database name `subtrack`. Adjust them if your `.env` differs.
- The backend and frontend each keep running in their own terminal. Stop them with `Ctrl+C`.

## V1 – Prerequisites

```powershell
py -3.14 --version
node --version
npm.cmd --version
docker --version
docker compose version
docker info --format '{{.ServerVersion}}'
```

**Expected:**

- [x] Python reports `3.14.11` and Node.js reports `v26.15.1`.
- [x] npm, Docker and Docker Compose each report a version.
- [x] The last command prints a version, which confirms that Docker is running.

## V2 – Configuration and secrets

Create the environment files. Skip a file that already exists, because copying would overwrite it.

```powershell
Copy-Item .env.example .env
Copy-Item frontend/.env.example frontend/.env
```

Set a strong, unique `POSTGRES_PASSWORD` in `.env`, as described in the README. Then run:

```powershell
git check-ignore .env frontend/.env
git check-ignore .env.example frontend/.env.example
git ls-files
```

**Expected:**

- [x] The first command prints both `.env` paths, so both files are ignored.
- [x] The second command prints nothing, so the example files can be committed.
- [x] The file list contains no real `.env` file, `.venv`, `node_modules` or `dist`.
- [x] The example files contain only placeholder values.

## V3 – Database

### Startup and version

```powershell
docker compose config --quiet
docker compose up -d --wait
docker compose ps
docker compose port db 5432
docker compose exec db psql -U subtrack -d subtrack -c "SELECT version();"
docker compose exec db psql -U subtrack -d subtrack -c "\dt"
```

**Expected:**

- [x] The first command reports no errors.
- [x] The `db` service is shown as `healthy`.
- [x] The port is published on `127.0.0.1`, not `0.0.0.0`.
- [x] The version starts with `PostgreSQL 17`.
- [x] `\dt` finds no tables.

### Persistence

PostgreSQL gives each database installation a unique identifier when it is first created. If the identifier is the same after the container is recreated, the stored data was kept.

```powershell
docker compose exec db psql -U subtrack -d subtrack -Atc "SELECT system_identifier FROM pg_control_system();"
docker compose down
docker compose up -d --wait
docker compose exec db psql -U subtrack -d subtrack -Atc "SELECT system_identifier FROM pg_control_system();"
```

**Expected:**

- [x] Both identifier commands print the same number.

Do not add `-v` to `docker compose down`, because that deletes the stored data.

## V4 – Backend installation and startup

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --reload
```

**Expected:**

- [x] Installation finishes without errors, and `pip check` reports no broken requirements.
- [x] The server reports that it is running on `http://127.0.0.1:8000`.
- [x] `http://127.0.0.1:8000/docs` opens in a browser and lists `GET /health`.

## V5 – Health endpoint

Keep the backend running and use a second terminal in the repository root.

### Database available

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

- [x] The status is `200 OK` and the body contains `"status":"ok"` and `"database":"ok"`.

### Database unavailable

```powershell
docker compose stop db
curl.exe -s -w "\nHTTP %{http_code} in %{time_total} seconds\n" http://127.0.0.1:8000/health
```

- [x] The status is `503` and the body contains `"status":"error"` and `"database":"unavailable"`.
- [x] The response takes less than 5 seconds.
- [x] Neither the response nor the backend log contains the password or a connection string.

### Backend startup without the database

With the database still stopped, restart the backend and repeat the previous `curl.exe` command.

- [x] The backend starts, and `/health` returns `503`.

### Recovery

Do not restart the backend.

```powershell
docker compose up -d --wait
curl.exe -i http://127.0.0.1:8000/health
```

- [x] The status is `200 OK` again.

### Frozen database

A frozen database keeps its connections open but stops answering. The automated tests simulate this with a fake PostgreSQL server, so the real database keeps running.

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v tests/test_database.py
```

- [x] `/health` returns `503` in less than 5 seconds, also for simultaneous requests.
- [x] Frozen connections are discarded, and no connection remains in use.
- [x] `/health` returns `200 OK` once the database answers again, without a backend restart.

## V6 – Automated backend tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Run the tests once with the database running and once after `docker compose stop db`.

**Expected:**

- [x] All tests pass in both runs, with no skipped tests.
- [x] The tests cover:
  - `/health` with the database available and unavailable.
  - The database check with a successful and a failed connection.
  - No password in the response or the log.
  - A missing variable named in the configuration error, without revealing other values.
  - Allowed and disallowed frontend origins.
  - Time limits with a frozen or slow database, a fully used pool and recovery.

Start the database again afterwards with `docker compose up -d --wait`.

## V7 – Frontend

```powershell
cd frontend
npm.cmd ci
npm.cmd run build
npm.cmd run dev
```

**Expected:**

- [x] Installation finishes without errors or warnings about unsupported Node.js versions.
- [x] The build finishes without TypeScript errors.
- [x] `http://localhost:5173` shows the SubTrack page without Vite sample content.
- [x] The browser console (`F12`) shows no errors.

## V8 – Frontend and backend communication

Use `http://localhost:5173`, because `http://127.0.0.1:5173` counts as a different origin. Reload the page after each change.

| Situation | How to create it | Expected page |
|---|---|---|
| Everything running | Start all three parts | Backend and database available |
| Database stopped | `docker compose stop db` | Backend available, database unavailable |
| Backend stopped | `Ctrl+C` in the backend terminal | Clear message that the backend cannot be reached |

- [x] All three situations show the expected result.

Start the backend and database again, then check the allowed origins:

```powershell
curl.exe -i -H "Origin: http://localhost:5173" http://127.0.0.1:8000/health
curl.exe -i -H "Origin: http://example.com" http://127.0.0.1:8000/health
```

- [x] The first response contains `access-control-allow-origin: http://localhost:5173`.
- [x] The second response does not contain `access-control-allow-origin`.

## V9 – README

- [x] The human developer can set up, start and test the project using only the README.
- [x] The README contains the content listed in R31.

## V10 – Scope and final review

```powershell
git status
git diff main --stat
```

- [x] Only files belonging to Phase 1 have changed.
- [x] There are no application tables, migrations, authentication or subscription features.
- [x] Configuration, database access, health-check logic and routes are in separate modules.
- [x] Completed groups in `plan.md` are marked with ✅.
- [x] The human developer has reviewed and understood the changes.

## Requirements coverage

| Requirements | Checks |
|---|---|
| R1 to R3 (structure) | V4, V7, V10 |
| R4 to R7 (frontend) | V7 |
| R8 to R9 (backend) | V4 |
| R10 to R15 (database) | V3, V5, V10 |
| R16 to R21 (health check) | V5, V6 |
| R22 to R26 (configuration) | V2, V6, V10 |
| R27 to R29 (tests) | V6 |
| R30 to R33 (README) | V9 |
| R34 to R36 (communication) | V8 |

All 36 requirements are recorded as satisfied through the documented automated and manual validation evidence. The automated tests do not prove each requirement individually.

## Results

Completed during Group 10 with the actual results.

| Check | Result | Date | Notes |
|---|---|---|---|
| V1 | Passed | 2026-12-25 | Python 3.14.11, Node.js v26.15.1, npm 11.21.3, Docker 29.10.2 and Docker Compose v5.8.1. Docker was running and reported server version 29.10.2. |
| V2 | Passed | 2026-12-25 | Both real `.env` files already existed, so the copy step was skipped. Git ignores both of them and neither example file. The list of tracked files contains no real `.env` file, `.venv`, `node_modules` or `dist`. The example files contain only placeholder values, including `POSTGRES_PASSWORD=change-me`. |
| V3 | Passed | 2026-12-25 | The Compose file was valid and the `db` service was healthy. The port was published on `127.0.0.1:5432`. The version was PostgreSQL 17.12, and `\dt` found no tables. After `docker compose down` and `docker compose up -d --wait`, the container was new and the identifier was still `7723281012839628838`, so the data was kept. |
| V4 | Passed | 2026-12-25 | The commands were run on the existing `.venv`, which already contained all pinned packages, so this was not a fresh installation. `pip install` finished without errors, and `pip check` reported no broken requirements. The server reported that it was running on `http://127.0.0.1:8000`. Microsoft Edge opened `/docs`, which listed `GET /health`. |
| V5 | Passed | 2026-12-25 | Tested with real PostgreSQL 17: `200` when running, `503` in about 2 seconds when stopped, and `200` again after recovery without a backend restart. The backend also started while the database was stopped. No password or connection string appeared in the responses or the log. After the time limits were added, a frozen database was simulated with a relay in front of the real PostgreSQL: `/health` returned `503` in at most 4.1 seconds with up to 100 simultaneous requests, no connection remained in use, and it returned `200` when the database answered again. |
| V6 | Passed | 2026-12-25 | The original 23 tests passed with PostgreSQL running and again with it stopped (15 configuration, 8 health). After the time limits were added, all 33 tests (10 new database tests) passed both with PostgreSQL running and with it stopped. A check of all connections opened by the tests confirmed that none went to the real database. None failed or were skipped. PostgreSQL was then restarted and became healthy, and the backend that was already running returned `200 OK` from `/health`. |
| V7 | Passed | 2026-12-25 | `npm ci` finished without errors, Node.js version warnings or known vulnerabilities. The production build finished without TypeScript errors. Microsoft Edge showed the SubTrack page without sample content or console errors. Vite stopped with an error when another program used port 5173. The SHA-256 fingerprints of `frontend/.env` and `frontend/.env.example` were the same before and after the setup. |
| V8 | Passed | 2026-12-25 | Tested in Microsoft Edge with the real backend and PostgreSQL. The page showed the expected message with everything running, with the database stopped (after about 2 seconds) and with the backend stopped, and it recovered after the database was started again. With a temporary fake backend, unexpected replies and a missing reply (10-second limit) showed the backend as unavailable. The configured origin was allowed and an unknown origin was not. |
| V9 | Passed | 2026-12-25 | Verified manually by the human developer, who followed the README setup instructions. PostgreSQL started and became healthy with `docker compose up -d --wait`. FastAPI started on `http://127.0.0.1:8000` and React/Vite on `http://localhost:5173`. The browser displayed the message that the backend and database are available. `http://127.0.0.1:8000/health` returned `200 OK` with `{"status":"ok","database":"ok"}`. All 33 backend tests passed with `.\.venv\Scripts\python.exe -m pytest`, run from the `backend` directory. |
| V10 | Passed | 2026-12-25 | The 38 files that differ from `main` all belong to Phase 1. The database has no application tables, `GET /health` is the only application endpoint, and a search of the code found no migrations, authentication or subscription features. Configuration, database access, health-check logic and routes are in separate modules. All ten groups in `plan.md` are marked with ✅. The human developer confirmed that they personally reviewed the Phase 1 changes and understand their overall purpose and how the main components fit together. |
