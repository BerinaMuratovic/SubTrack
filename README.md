# SubTrack

SubTrack is a web application for managing recurring subscriptions in one place. It is being developed as a university Software Engineering project.

## Current status

SubTrack is in **Phase 1 – Project Foundation**. This phase provides the technical base:

- A web page that shows whether the backend and database are available.
- A backend with a `/health` endpoint.
- A local PostgreSQL database, without application tables.
- Automated backend tests.

**User accounts and subscription management are not implemented yet.** The planned phases are described in the [roadmap](docs/roadmap.md).

## Technology stack

| Part | Technology |
|---|---|
| Frontend | React 19, TypeScript 7, Vite 8 |
| Backend | Python 3.14, FastAPI, SQLAlchemy |
| Database | PostgreSQL 17, running in Docker |
| Tests | pytest |

## Prerequisites

The project was developed on Windows 11 with these versions:

| Tool | Tested version |
|---|---|
| [Git](https://git-scm.com/) | 2.56.0 |
| [Python](https://www.python.org/) | 3.14.11 |
| [Node.js](https://nodejs.org/), which includes npm | 26.15.1 |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/), which includes Docker Compose | Docker 29.10.2, Compose 5.8.1 |

Start Docker Desktop, then check the tools in PowerShell:

```powershell
git --version
py -3.14 --version
node --version
npm.cmd --version
docker compose version
docker info --format '{{.ServerVersion}}'
```

Each command should print a version. The last one works only while Docker is running.

## Project structure

```text
SubTrack/
├── .env.example              template for database and backend settings
├── .gitignore                files that Git must not track
├── docker-compose.yml        local PostgreSQL database
├── README.md
├── backend/
│   ├── requirements.txt      Python packages
│   ├── pytest.ini            test settings
│   ├── app/
│   │   ├── main.py           creates the FastAPI application
│   │   ├── config.py         reads and checks the settings
│   │   ├── database.py       configures the database connection
│   │   ├── routes/           handles requests, such as GET /health
│   │   └── services/         contains the logic, such as the database check
│   └── tests/                automated backend tests
├── frontend/
│   ├── .env.example          template for public frontend settings
│   ├── package.json          npm packages and commands
│   ├── package-lock.json     exact versions of all npm packages
│   ├── index.html            the page that loads the React application
│   ├── vite.config.ts        Vite settings, including port 5173
│   ├── tsconfig.json         TypeScript settings
│   ├── tsconfig.app.json     TypeScript settings for the browser code
│   ├── tsconfig.node.json    TypeScript settings for vite.config.ts
│   ├── public/               the browser tab icon
│   └── src/
│       ├── main.tsx          starts React
│       ├── App.tsx           the SubTrack page
│       ├── index.css         styling
│       └── api/health.ts     asks the backend for its status
└── docs/                     project description, roadmap and specifications
```

## Initial setup

Do these steps once. The commands are for Windows PowerShell.

### 1. Get the code

```powershell
git clone https://github.com/BerinaMuratovic/SubTrack.git
cd SubTrack
```

This downloads the `main` branch. It contains the application only after Phase 1 has been merged into `main`. Until then, `main` contains only documentation, and the application is on the `feature/phase-1-foundation` branch.

### 2. Create the settings files

```powershell
Copy-Item .env.example .env
Copy-Item frontend/.env.example frontend/.env
```

Do not repeat this step later, because copying again overwrites your settings.

Open the new `.env` file:

```powershell
notepad .env
```

Replace `change-me` with a strong, unique password that you do not use anywhere else. Put it in single quotes, so that special characters are read correctly:

```dotenv
POSTGRES_PASSWORD='your-own-password'
```

The quotes are not part of the password. Do not use `'`, `\` or `$` in the password, because these characters have a special meaning in `.env` files.

Save the file before you start the database for the first time. Make sure you edit `.env` and not `.env.example`.

You do not need to change `frontend/.env`.

### 3. Install the backend packages

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd ..
```

This installs the packages into `backend/.venv`, separate from other Python projects.

### 4. Install the frontend packages

```powershell
cd frontend
npm.cmd ci
cd ..
```

## Run SubTrack

Start Docker Desktop first. The backend and frontend each need their own terminal. Open every terminal in the `SubTrack` folder.

### 1. Start the database

```powershell
docker compose up -d --wait
```

The first start takes longer because Docker downloads PostgreSQL. The command finishes when the database is ready.

### 2. Start the backend

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --reload
```

### 3. Start the frontend

In a second terminal:

```powershell
cd frontend
npm.cmd run dev
```

Open <http://localhost:5173>.

### Stop SubTrack

Press `Ctrl+C` in the backend and frontend terminals. Then stop the database from the `SubTrack` folder:

```powershell
docker compose stop
```

Your data is kept. Do not use `docker compose down -v`, because it permanently deletes the database.

## Check that it works

The page at <http://localhost:5173> shows one of these messages:

| Message | Meaning |
|---|---|
| Checking the connection… | The check is still running. |
| The backend and database are available. | Everything works. |
| The backend is available, but the database is unavailable. | Start the database, then reload the page. |
| The backend cannot be reached or is not working correctly. | Check the backend terminal, then reload the page. |

The page checks once when it loads, so reload it after every change.

You can also check the backend directly:

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

| Situation | Status | Response |
|---|---|---|
| Database available | `200` | `{"status":"ok","database":"ok"}` |
| Database unavailable | `503` | `{"status":"error","database":"unavailable"}` |

The API documentation is at <http://127.0.0.1:8000/docs> while the backend is running.

## Tests and production build

Run the backend tests from the `SubTrack` folder:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ..
```

All tests should pass. They do not need Docker, a running database or a `.env` file.

Build the frontend from the `SubTrack` folder:

```powershell
cd frontend
npm.cmd run build
```

This checks the TypeScript code and writes the result to `frontend/dist`.

## Troubleshooting

### `docker` is not recognized, or Docker cannot connect

Start Docker Desktop and wait until it is running. If you have just installed it, open a new terminal.

### PowerShell says that running scripts is disabled

Use the commands exactly as written here. `npm.cmd` and `.\.venv\Scripts\python.exe` work without changing PowerShell's security settings.

### Docker Compose says that a required variable is missing

Check that `.env` exists in the `SubTrack` folder and contains every setting from `.env.example`.

### The backend stops with "Field required"

The message names the missing setting. Add it to `.env`.

### A port is already in use

Close the other program that uses the port. SubTrack uses these ports:

| Port | Used by |
|---|---|
| 5432 | Database |
| 8000 | Backend |
| 5173 | Frontend |

### The page says that the backend cannot be reached, but the backend is running

Open <http://localhost:5173>, not `http://127.0.0.1:5173`. The backend accepts browser requests only from the address in `CORS_ORIGINS`.

### A change in `frontend/.env` has no effect

Stop the frontend with `Ctrl+C` and start it again.

### The database is running, but the page says it is unavailable

The password in `.env` may differ from the one in PostgreSQL. Follow the steps below to set a new one.

## Change the database password

PostgreSQL uses the password from `.env` only when the database is first created. To change it later, update both PostgreSQL and `.env`.

1. Open the PostgreSQL prompt from the `SubTrack` folder:

   ```powershell
   docker compose exec db psql -U subtrack -d subtrack
   ```

2. At the `subtrack=#` prompt, enter:

   ```text
   \password subtrack
   ```

   Enter the new password twice, without quotes. Nothing appears while you type.

3. Enter `\q` to leave the prompt.

4. Save the same password in `.env`, in single quotes as described in [Create the settings files](#2-create-the-settings-files).

5. Apply the new setting, then restart the backend:

   ```powershell
   docker compose up -d --wait
   ```

## Security

- Never commit `.env` or `frontend/.env`. Git ignores both files.
- Use a strong, unique database password.
- Keep only placeholder values in the `.env.example` files, because they are committed.
- Never put secrets in `frontend/.env`. Its values are visible in the browser.
- Do not share the output of `docker compose config`, because it shows your database password.
- Run `git status` before every commit and check the list of files.

## macOS and Linux

These commands have not been tested. Use them instead of the Windows versions:

| Windows | macOS and Linux |
|---|---|
| `Copy-Item .env.example .env` | `cp .env.example .env` |
| `notepad .env` | Open `.env` in any text editor |
| `py -3.14` | `python3.14` |
| `.\.venv\Scripts\python.exe` | `.venv/bin/python` |
| `npm.cmd` | `npm` |
| `curl.exe` | `curl` |

The Docker and Git commands are the same.
