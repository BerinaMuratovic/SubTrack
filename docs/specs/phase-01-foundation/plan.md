# Phase 1 – Project Foundation: Implementation Plan

**Status:** Approved on 2026-12-25

This plan implements the approved `requirements.md`. Groups are completed in order, and each finished group is marked with ✅. Checks such as V3 refer to `validation.md`.

## Selected package versions

Direct dependencies are pinned to exact versions so that every installation gives the same result.

| Backend package | Version | Purpose |
|---|---|---|
| `fastapi` | 0.168.5 | Web framework |
| `uvicorn` | 0.58.0 | Server that runs the FastAPI application |
| `sqlalchemy` | 2.1.10 | Database access |
| `psycopg[binary]` | 3.3.11 | PostgreSQL driver |
| `pydantic-settings` | 2.16.4 | Reads and validates environment variables |
| `pytest` | 9.2.0 | Runs the tests |
| `httpx2` | 2.18.2 | Preferred by FastAPI's test client |

| Frontend package | Version | Purpose |
|---|---|---|
| `react`, `react-dom` | 19.3.1 | User interface |
| `vite` | 8.4.6 | Development server and production build |
| `@vitejs/plugin-react` | 6.4.0 | React support in Vite |
| `typescript` | 7.1.2 | Type checking |
| `@types/react` | 19.3.4 | Type definitions for React |
| `@types/react-dom` | 19.3.0 | Type definitions for React DOM |
| `@types/node` | 26.6.12 | Type definitions for the Vite configuration |

## Planned structure

```text
SubTrack/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py              creates the application
│   │   ├── config.py            reads environment variables
│   │   ├── database.py          creates the database connection
│   │   ├── routes/health.py     handles GET /health
│   │   └── services/health.py   checks the database
│   └── tests/
│       ├── conftest.py
│       ├── fake_postgres.py     stands in for PostgreSQL
│       ├── test_config.py
│       ├── test_database.py
│       └── test_health.py
└── frontend/
    ├── .env.example
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── main.tsx
        ├── App.tsx
        └── api/health.ts
```

Python packages also contain `__init__.py` files. The frontend also contains `index.html`, `package-lock.json`, TypeScript configuration, a stylesheet and an icon.

## Group 1 – Prerequisites and feature branch ✅

**Result:** The tools are ready and Phase 1 has its own branch.

1. The human developer installs and starts Docker Desktop, then V1 is run.
2. Create `feature/phase-1-foundation` from the latest local `main`.
3. With approval, commit the Phase 1 specification and the related documentation updates.

**Files:** no new files.

## Group 2 – Configuration and secret protection ✅

**Result:** Secrets are ignored by Git before any real `.env` file exists.

1. Create `.gitignore` for `.env` files, virtual environments, `node_modules`, build output and caches. Keep `.env.example` files tracked.
2. Create the root `.env.example` with these variables:

   | Variable | Example value |
   |---|---|
   | `POSTGRES_USER` | `subtrack` |
   | `POSTGRES_PASSWORD` | `change-me` |
   | `POSTGRES_DB` | `subtrack` |
   | `POSTGRES_HOST` | `127.0.0.1` |
   | `POSTGRES_PORT` | `5432` |
   | `CORS_ORIGINS` | `["http://localhost:5173"]` |

3. Create `frontend/.env.example` with `VITE_API_URL=http://127.0.0.1:8000`. If the scaffolding tool in Group 7 requires an empty directory, create this file there instead.
4. The human developer copies the root `.env.example` to `.env` and chooses a local password.

**Files created:** `.gitignore`, `.env.example`, `frontend/.env.example`

**Checks:** V2

## Group 3 – PostgreSQL ✅

**Result:** A local PostgreSQL 17 database starts with one command.

1. Create `docker-compose.yml` with one service named `db`, using `postgres:17`.
2. Read the credentials from the root `.env`, and stop with an error if one is missing.
3. Publish the port on `127.0.0.1` only.
4. Store data in a named volume so that it survives restarts.
5. Add a container health check so that `docker compose up -d --wait` waits until PostgreSQL is ready.

**Files created:** `docker-compose.yml`

**Checks:** V3

## Group 4 – Backend skeleton and configuration ✅

**Result:** FastAPI starts and reads validated settings.

1. Create `requirements.txt`, the virtual environment and the package structure.
2. Create `config.py`, which loads the root `.env` regardless of the current directory. A missing variable stops startup with its name.
3. Store the password as a secret type and hide input values in configuration errors, so that errors and logs do not reveal it.
4. Create `main.py` with a `create_app` function. Building the application in a function lets tests supply their own settings without a real `.env`.
5. Allow browser requests only from the addresses in `CORS_ORIGINS`.
6. Add `test_config.py` with the configuration tests.

**Files created:** `backend/requirements.txt`, `backend/pytest.ini`, `backend/app/__init__.py`, `backend/app/main.py`, `backend/app/config.py`, `backend/tests/conftest.py`, `backend/tests/test_config.py`

**Checks:** V4, and the configuration tests in V6

## Group 5 – Database connection and health endpoint ✅

**Result:** `GET /health` reports the current state of the backend and database.

1. Create `database.py` with a synchronous SQLAlchemy engine. It connects only when needed, so the backend can start without the database.
2. Enable a connection check so that the backend recovers after a database restart, and set these limits to meet the 5-second limit (R19):

   | Limit | Value | Applies to |
   |---|---|---|
   | Whole health check | 4 seconds | Health check only |
   | One answer from the database | 1 second | Health check only |
   | Opening a connection | 2 seconds | Entire engine |
   | Waiting for a free pool connection | 0.5 seconds | Entire engine |

   A connection that does not answer in time is closed, and SQLAlchemy discards it.
3. Create `services/health.py`, which runs `SELECT 1` within the time limit and returns whether it succeeded. On failure, it logs only the error type.
4. Create `routes/health.py`, which converts the result into the `200` or `503` response, and register it in `main.py`.

**Files created:** `backend/app/database.py`, `backend/app/services/__init__.py`, `backend/app/services/health.py`, `backend/app/routes/__init__.py`, `backend/app/routes/health.py`

**Files modified:** `backend/app/main.py`

**To reconsider in Phase 2:** The 0.5-second pool limit applies to every use of the engine, not just `/health`. When all connections are in use, a normal application query would fail after 0.5 seconds. Phase 2 must choose a suitable value or a separate engine when it introduces application queries.

**Checks:** V5

## Group 6 – Backend health tests ✅

**Result:** Automated tests cover the health behavior without Docker.

1. Test the `200` and `503` responses and their exact bodies.
2. Test the database check itself with a mocked engine, for both success and failure.
3. Test that neither the response nor the log contains the password when the connection fails.
4. Test that a configured frontend origin is allowed and an unknown origin is not.
5. Test the time limits with real connections to a small fake PostgreSQL server: a frozen connection, recovery, simultaneous requests, a fully used pool and a slow first start.

**Files created:** `backend/tests/test_health.py`, `backend/tests/fake_postgres.py`, `backend/tests/test_database.py`

**Files modified:** `backend/tests/conftest.py`

**Checks:** V6

## Group 7 – Frontend skeleton ✅

**Result:** A minimal SubTrack page runs and builds.

1. Generate Vite's official React and TypeScript template in a temporary folder. The `frontend` folder already contains environment files, which the generator could overwrite.

   ```powershell
   New-Item -ItemType Directory "$env:TEMP\subtrack-vite"
   Push-Location "$env:TEMP\subtrack-vite"
   npm.cmd create --yes vite@9.4.2 template -- --template react-ts --no-interactive
   Pop-Location
   ```

2. Copy only the needed files into `frontend`. This leaves out the sample content, the template's own README and `.gitignore`, and the Oxlint linter, which is not part of the approved stack.

   ```powershell
   $template = "$env:TEMP\subtrack-vite\template"
   New-Item -ItemType Directory frontend\src, frontend\public
   Copy-Item "$template\index.html", "$template\vite.config.ts", "$template\tsconfig.json", "$template\tsconfig.app.json", "$template\tsconfig.node.json" frontend
   Copy-Item "$template\src\main.tsx" frontend\src
   ```

3. Create `package.json` with the exact package versions listed above.
4. Create a simple page with the SubTrack name.
5. Fix the development port at 5173. Vite then reports an error if the port is in use, instead of choosing a port the backend does not allow.

**Files created:** `frontend/package.json`, `frontend/package-lock.json`, `frontend/index.html`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/tsconfig.app.json`, `frontend/tsconfig.node.json`, `frontend/public/favicon.svg`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/index.css`

**Checks:** V7

## Group 8 – Frontend and backend communication ✅

**Result:** The page shows whether the backend and database are available.

1. Create `api/health.ts`, which reads `VITE_API_URL` and calls `/health`. It treats `503` as a valid answer meaning that the database is unavailable.
2. Update `App.tsx` to show one of four states: checking, all available, database unavailable, or backend unreachable.

**Files created:** `frontend/src/api/health.ts`

**Files modified:** `frontend/src/App.tsx`, `frontend/src/index.css`

**Checks:** V8

## Group 9 – README ✅

**Result:** A new developer can run the project using only the README.

1. Write the project overview, technology stack and prerequisites.
2. Write the setup, startup, health-check and test instructions for PowerShell, noting differences for macOS and Linux.
3. Add solutions for likely problems: Docker not running, a port already in use, and a changed database password.

**Files created:** `README.md`

**Checks:** V9

## Group 10 – Final validation and handover ✅

**Result:** Phase 1 is ready for human review.

1. Run every check in `validation.md` and record the actual results.
2. Confirm that no secrets or later-phase features are included.
3. Provide the handover report required by `CLAUDE.md`, including push and pull request instructions.

**Files modified:** `docs/specs/phase-01-foundation/plan.md`, `docs/specs/phase-01-foundation/validation.md`

**Checks:** V1 to V10

## Commits

Commits are small, follow the groups and are created only with the human developer's approval. Claude does not push or create pull requests.
