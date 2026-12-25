# Phase 1 – Project Foundation: Requirements

**Status:** Approved on 2026-12-25

**Roadmap phase:** Phase 1 – Project Foundation and Skeleton

## 1. Goal

Provide a working project skeleton: a React frontend, a FastAPI backend and a PostgreSQL database that a developer can run locally by following the README. This phase contains no subscription-management features.

## 2. Scope

### In scope

- Separate `frontend` and `backend` directories.
- React application using TypeScript and Vite.
- FastAPI backend.
- Local PostgreSQL using Docker Compose.
- Verified connection from FastAPI to PostgreSQL.
- `/health` endpoint covering the backend and the database.
- Environment variables, example environment files and `.gitignore`.
- Basic backend tests.
- README with installation, startup and test instructions.

### Out of scope

- Application tables, models and migrations (Phase 2).
- Authentication (Phase 3).
- Subscription and category functionality (Phases 4 and 5).
- n8n, MCP and RAG (Phases 6 to 8).
- Terraform, GitHub Actions and deployment (Phase 9).
- Running the frontend or backend in Docker.
- Automated frontend tests.

## 3. Requirements

References such as D1 point to the approved decisions in section 5.

### 3.1 Project structure

- **R1.** The repository has separate top-level `frontend` and `backend` directories.
- **R2.** Each application has its own dependency list and can be installed and started without the other.
- **R3.** In the backend, configuration, database access, health-check logic and route handlers are in separate modules.

### 3.2 Frontend

- **R4.** The frontend is a React application written in TypeScript and built with Vite.
- **R5.** The development server starts with one documented command and shows a page identifying the application as SubTrack.
- **R6.** The production build completes without TypeScript errors.
- **R7.** Vite's sample content is removed.

### 3.3 Backend

- **R8.** The backend is a FastAPI application that starts with one documented command.
- **R9.** FastAPI's generated API documentation is available at `/docs` in local development.

### 3.4 Database

- **R10.** One documented Docker Compose command starts PostgreSQL locally.
- **R11.** The PostgreSQL image is pinned to a specific major version.
- **R12.** Database data survives stopping and restarting the container.
- **R13.** The database port is reachable only from the developer's own computer.
- **R14.** The backend connects using settings from environment variables and verifies the connection by running a simple query such as `SELECT 1`.
- **R15.** This phase creates no application tables or migrations.

### 3.5 Health check

- **R16.** `GET /health` requires no authentication and returns JSON.
- **R17.** Each request performs a new database check, so the result reflects the current state.
- **R18.** The endpoint responds as follows (D4):

  | Situation | HTTP status | Body |
  |---|---|---|
  | Backend and database available | `200 OK` | `{"status": "ok", "database": "ok"}` |
  | Backend running, database unavailable | `503 Service Unavailable` | `{"status": "error", "database": "unavailable"}` |

- **R19.** If the database is unavailable, the endpoint responds within 5 seconds.
- **R20.** The backend starts and keeps running when the database is unavailable. `/health` reports success again once the database returns, without a backend restart.
- **R21.** Responses never contain credentials, connection strings or internal error details. The failure is logged on the backend without the password.

### 3.6 Configuration and secrets

- **R22.** Database credentials and environment-specific settings come from environment variables and are not hard-coded.
- **R23.** Committed `.env.example` files list every required variable with placeholder values.
- **R24.** If a required backend variable is missing, startup fails with a message naming that variable.
- **R25.** `.gitignore` excludes real `.env` files, Python virtual environments, `node_modules`, build output and caches, but not `.env.example` files.
- **R26.** The frontend contains no secrets. Variables prefixed with `VITE_` are included in the code sent to the browser and are therefore public.

### 3.7 Backend tests

- **R27.** One documented command runs all backend tests.
- **R28.** The tests cover at least:
  - `/health` when the database is available (`200` and the expected body).
  - `/health` when the database is unavailable (`503` and the expected body).
  - The unavailable response does not expose connection details.
  - A missing required variable produces a clear configuration error.
- **R29.** The tests give the same result whether or not PostgreSQL is running (D5).

### 3.8 README

- **R30.** A `README.md` is created in the repository root. It does not exist yet.
- **R31.** It contains the project overview, technology stack, prerequisites, environment setup, startup instructions for all three parts, a way to verify `/health`, and test instructions.
- **R32.** Commands work in Windows PowerShell. Differences for macOS and Linux are noted.
- **R33.** A developer with the prerequisites installed can start the project using only the README.

### 3.9 Frontend and backend communication (D1)

- **R34.** The frontend page calls `GET /health` and shows whether the backend and database are available.
- **R35.** If the backend cannot be reached, the page shows a clear message instead of failing.
- **R36.** The backend address comes from an environment variable. The backend accepts browser requests only from configured frontend origins.

## 4. Assumptions

- **A1.** Development takes place on Windows. Docker Desktop is a prerequisite and must be installed before the database can be started.
- **A2.** Docker Compose runs only PostgreSQL. The frontend and backend run directly on the developer's computer.
- **A3.** The configuration covers local development only. Production settings belong to Phase 9.

## 5. Approved decisions

Approved by the human developer on 2026-12-25.

| Decision | Approved choice | Reason |
|---|---|---|
| **D1. Frontend and backend communication** | Included in Phase 1 (R34 to R36). | The roadmap requires it as a completion criterion. |
| **D2. Documentation updates** | The constitution, project description and roadmap are updated to match these decisions. | Documentation must describe the actual project. |
| **D3. Database access** | SQLAlchemy with the psycopg driver and synchronous access. Only the connection is configured in this phase. | Phase 2 already needs SQLAlchemy, and synchronous code is simpler to understand and test. |
| **D4. Health check** | One `/health` endpoint that returns `503` when the database is unavailable. | Monitoring tools can detect a failure from the status code. |
| **D5. Tests** | pytest with the database check mocked. The real connection is verified manually. | Tests are fast and do not need Docker. |
| **D6. Versions and packages** | See the table below. | The installed versions are compatible, so no change is needed. |
| **D7. Environment files** | A root `.env` for Docker Compose and the backend, and `frontend/.env` for public frontend settings. | Database credentials are defined only once. |

### Versions (D6)

Compatibility was checked on 2026-12-25 against the package information published on PyPI and npm. It will be confirmed by the actual installation during implementation.

| Tool | Version | Compatibility |
|---|---|---|
| Python | 3.14.11 (installed) | All selected backend packages declare support for Python 3.14, and ready-built Windows packages are available. |
| Node.js | 26.15.1 (installed) | Vite 8 requires Node.js 20.19 or later in the 20 series, or 22.12 or later. |
| PostgreSQL | 17 | Runs in Docker using the official `postgres:17` image. |

Backend packages are installed with `pip` into a `venv` virtual environment and listed in `requirements.txt`. Frontend packages are installed with npm. Exact package versions are listed in `plan.md`.

## 6. Acceptance summary

Phase 1 meets its requirements when:

- The database, backend and frontend start by following the README.
- `/health` returns the specified response with the database running and with it stopped.
- The frontend displays the status of the backend and the database.
- All backend tests pass.
- No credentials or real `.env` files are tracked by Git.
- No functionality from later phases has been added.

Detailed checks are defined in `validation.md`.
