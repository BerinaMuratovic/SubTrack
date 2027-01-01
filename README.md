# SubTrack

SubTrack is a web application for managing recurring subscriptions in one place. It is being developed as a university Software Engineering project.

## Current status

Phases 1 to 5 are implemented. After logging in, you can manage your subscriptions in the browser:

- Pages for registration and login, a dashboard, and pages for subscriptions, renewals and categories.
- Calculated renewal dates, and costs per month and per year for each subscription, category and currency.
- A backend with endpoints for accounts, categories, subscriptions and spending, and a `/health` endpoint.
- A local PostgreSQL database with seven tables: users, sessions, categories, subscriptions, reminder rules, the connections between subscriptions and reminder rules, and reminder notifications.
- A command that creates and updates the tables, and an optional command that adds sample data.
- Automated backend and database tests.

**SubTrack does not send reminders yet.** They are planned for Phase 6. All phases are described in the [roadmap](docs/roadmap.md).

## Technology stack

| Part | Technology |
|---|---|
| Frontend | React 19, React Router 8, TypeScript 7, Vite 8 |
| Backend | Python 3.14, FastAPI, SQLAlchemy, Alembic, Argon2 for password hashing |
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
│   ├── alembic.ini           Alembic settings, without passwords
│   ├── migrations/           the steps that create and change the tables
│   ├── app/
│   │   ├── main.py           creates the FastAPI application
│   │   ├── config.py         reads and checks the settings
│   │   ├── database.py       configures the database connection
│   │   ├── models.py         describes the seven tables
│   │   ├── schemas.py        checks the input and describes the answers
│   │   ├── dependencies.py   checks who is logged in and which website sends a request
│   │   ├── connection_checks.py    checks which database a connection uses
│   │   ├── migrate_development.py  creates or updates the tables
│   │   ├── seed.py           adds the sample data
│   │   ├── routes/           handles requests, such as POST /auth/login
│   │   └── services/         contains the logic, such as renewal dates and spending
│   └── tests/                automated backend tests
│       └── database/         tests that need PostgreSQL
├── frontend/
│   ├── .env.example          template for public frontend settings
│   ├── package.json          npm packages and commands
│   ├── package-lock.json     exact versions of all npm packages
│   ├── index.html            the page that loads the React application
│   ├── vite.config.ts        Vite settings: port 5173 and forwarding /api to the backend
│   ├── tsconfig.json         TypeScript settings
│   ├── tsconfig.app.json     TypeScript settings for the browser code
│   ├── tsconfig.node.json    TypeScript settings for vite.config.ts
│   ├── public/               the browser tab icon
│   └── src/
│       ├── main.tsx          starts React
│       ├── App.tsx           decides which address shows which page
│       ├── auth.tsx          knows whether the user is logged in
│       ├── useData.ts        loads the data of a page
│       ├── useAction.ts      runs an action, such as saving, and keeps its error
│       ├── money.ts          shows, sorts and compares amounts without rounding them
│       ├── dates.ts          shows dates, such as 31 Jan 2027
│       ├── index.css         the design of all pages
│       ├── api/              sends requests to the backend
│       ├── components/       parts of the pages, such as forms, lists and confirmations
│       └── pages/            one file for each page, such as the dashboard
└── docs/                     project description, roadmap and specifications
```

## Initial setup

Do these steps once. The commands are for Windows PowerShell.

### 1. Get the code

```powershell
git clone https://github.com/BerinaMuratovic/SubTrack.git
cd SubTrack
```

This downloads the `main` branch.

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

Keep the example values of `POSTGRES_DB` and `POSTGRES_HOST`. The database commands below work only with them.

Keep `SESSION_COOKIE_SECURE=false` on your computer. With `true`, browsers send the login cookie only over HTTPS. The published website will need `true`.

You do not need to change the new `frontend/.env`. Its address `/api` makes Vite forward requests to the backend, so the browser sees only one website. The login cookie needs this.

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

### 5. Start the database

Start Docker Desktop, then run:

```powershell
docker compose up -d --wait
```

The first start takes longer because Docker downloads PostgreSQL. The command finishes when the database is ready.

### 6. Create the tables

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.migrate_development
cd ..
```

This creates the seven empty tables. [Create or update the tables](#create-or-update-the-tables) explains the command.

### 7. Add sample data (optional)

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed
cd ..
```

This adds invented data for two sample users. [Add sample data](#add-sample-data) explains the command.

## Run SubTrack

Start Docker Desktop first. The backend and frontend each need their own terminal. Open every terminal in the `SubTrack` folder.

### 1. Start the database

```powershell
docker compose up -d --wait
```

The command finishes when the database is ready.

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

Open <http://localhost:5173>. If everything works, you see the login page or your dashboard, without a message at the top.

A message at the top appears only if something is wrong:

| Message | Solution |
|---|---|
| The backend is available, but the database is unavailable. | Start the database. |
| The backend cannot be reached or is not working correctly. | Check the backend terminal. |

SubTrack checks the connection whenever a page opens. During a problem, it checks again every few seconds, so the message disappears by itself. If a page could not load its data, select **Try again**.

You can also check the backend directly:

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

| Situation | Status | Response |
|---|---|---|
| Database available | `200` | `{"status":"ok","database":"ok"}` |
| Database unavailable | `503` | `{"status":"error","database":"unavailable"}` |

The API documentation is at <http://127.0.0.1:8000/docs> while the backend is running. [Try the API](#try-the-api) explains how to use it.

## Create an account

1. Open <http://localhost:5173>. Without a login, you are sent to the login page.
2. Select **Register**.
3. Enter an email address and a password with 15 to 128 characters. Spaces are allowed, so a sentence works well. Do not use a password from another website.
4. Select **Create account**. You are now logged in, and the dashboard opens. Your email is at the top of every page.

- The account exists only in your local database. SubTrack does not send a confirmation email.
- Each email can have only one account. Capital and small letters make no difference.
- A login lasts 7 days, even if you restart SubTrack. After that, a message asks you to log in again. Entries that were not saved are then lost.
- **Log out** ends the login only in the browser you are using.
- A forgotten password cannot be reset yet.

## Use SubTrack

The links at the top lead to four pages:

| Page | What you can do |
|---|---|
| **Dashboard** | See your total costs, the renewals of the next 30 days, the spending by category and your largest expenses. Only active subscriptions count. |
| **Subscriptions** | See all subscriptions, and create new ones. Select a name to see its details, edit it, change its status or delete it. |
| **Renewals** | See the next renewal of every active subscription, grouped by month. |
| **Categories** | Create, rename and delete categories. The subscriptions of a deleted category are kept without a category. |

- **Prices** can have a comma or a point, such as `12,99` or `12.99`. Do not use separators for thousands.
- **Currencies** are never mixed or converted. Each one has its own totals.
- **The renewal date** is any date on which the subscription renews. SubTrack calculates the later renewals from it.
- **Pause** stops a subscription from counting as spending. You can activate it again at any time.
- **Cancel subscription** keeps the record with the status `cancelled`. It does not cancel your contract with the provider.
- **Delete** removes a subscription permanently, including its notes.
- "Today" is the current date in UTC, so shortly after midnight it can still be the previous day.
- A change made in another browser tab appears only after you reload the page.

## Try the API

You do not need the API to use SubTrack, but it helps to understand and test the backend. The documentation page at <http://127.0.0.1:8000/docs> can send requests to the backend. Everything you create there is saved in your local database.

### Allow the documentation page (optional)

The backend refuses browser requests that can change data with `403` if their origin is not in `CORS_ORIGINS`. The origin is the address of the website that sends the request. With the example settings, you therefore cannot log in, or create, change or delete anything on the documentation page.

To allow them on your computer:

1. Change this line in `.env`, not in `.env.example`:

   ```dotenv
   CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:8000"]
   ```

2. Stop the backend with `Ctrl+C` and start it again. It reads `.env` only when it starts, and `--reload` does not notice changes in this file.

Use this additional address only on your own computer, never for a published website.

### Send a request

1. Open exactly <http://127.0.0.1:8000/docs>. With `localhost`, the origin is different, and changes are refused.
2. Open `POST /auth/login`, select **Try it out**, enter your email and password, and select **Execute**. To create a new account, use `POST /auth/register` instead. The browser then sends the login cookie with every request.
3. Open another endpoint and do the same. The result is under **Server response**.

After a login or registration, the page shows your password in the **Curl** box. Do not share screenshots of it.

This is an example for `POST /subscriptions`:

```json
{
  "service_name": "Netflix",
  "price": "12.99",
  "currency": "EUR",
  "billing_cycle": "monthly",
  "renewal_date": "2027-01-31"
}
```

### Endpoints

All of these need a login. You can use only your own data. Another user's record gives the same `404` as one that does not exist.

| Endpoint | Purpose |
|---|---|
| `GET /categories` | List your categories |
| `POST /categories` | Create a category |
| `PATCH /categories/{category_id}` | Rename a category |
| `DELETE /categories/{category_id}` | Delete a category. Its subscriptions are kept without a category. |
| `GET /subscriptions` | List your subscriptions, starting with the next renewal |
| `POST /subscriptions` | Create a subscription |
| `GET /subscriptions/{subscription_id}` | Read one subscription |
| `PATCH /subscriptions/{subscription_id}` | Change only the fields that you send |
| `DELETE /subscriptions/{subscription_id}` | Delete a subscription permanently |
| `GET /spending` | Show what your active subscriptions cost |

- **Prices** are text with at most two decimals, such as `"12.99"`.
- **Currencies:** EUR, USD, GBP, CHF, BAM, RSD, SEK, NOK, DKK, PLN, CZK, HUF, CAD and AUD. Amounts in different currencies are never added together.
- **Billing cycles:** `weekly`, `monthly`, `quarterly` and `yearly`.
- **Status:** `active`, `paused` or `cancelled`. Only active subscriptions count as spending, and each needs a renewal date.
- **`monthly_cost`** and **`yearly_cost`** are calculated from the price, also for paused and cancelled subscriptions. A year has 52 weeks, 12 months or 4 quarters. The monthly cost is the yearly cost divided by 12. Both are rounded to two decimals, and you cannot send them.
- **`renewal_date`** is the original date that you enter. You can change it when creating or updating your subscription.
- **`next_renewal_date`** is calculated from it: the first renewal that is today or later. If a month is too short, its last day is used. For example, January 31 is followed by February 28 and then March 31. In a leap year, it is February 29. The field is `null` for paused and cancelled subscriptions, and you cannot send it.

## Update an existing installation

Do not copy the settings files again, because this would overwrite your settings.

1. Stop the backend and the frontend with `Ctrl+C`. On Windows, running programs can lock package files.

2. Get the latest code:

   ```powershell
   git switch main
   git pull --ff-only
   ```

   `--ff-only` updates the branch only if no merge is necessary. If Git reports an error, for example because of local changes, stop and resolve it first. Do not force the update or delete local changes.

3. Compare your settings files with the example files. Add missing settings, but keep your own password.

   Phase 3 changed two settings. If your installation is older, do this once:

   - Add this line to `.env`:

     ```dotenv
     SESSION_COOKIE_SECURE=false
     ```

   - Change the address in `frontend/.env` to:

     ```dotenv
     VITE_API_URL=/api
     ```

   Phases 4 and 5 added no required setting.

4. Update the backend packages:

   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   cd ..
   ```

5. Update the frontend packages:

   ```powershell
   cd frontend
   npm.cmd ci
   cd ..
   ```

6. Start Docker Desktop, then start the database:

   ```powershell
   docker compose up -d --wait
   ```

7. Check with `alembic current` whether a migration is missing, as described in [Create or update the tables](#create-or-update-the-tables). If one is missing, apply it with `python -m app.migrate_development`, as shown there. Never use `alembic upgrade` for this. Phase 3 added migration `0002`. Phases 4 and 5 added none.

8. Start the backend and the frontend again, as described in [Run SubTrack](#run-subtrack).

## Database commands

Both commands change the local development database `subtrack`. They never run automatically.

### Create or update the tables

A migration is a file that describes a change to the tables. This command applies all missing migrations:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.migrate_development
cd ..
```

You need it once during the initial setup, and again only when an update contains a new migration. This command shows whether one is missing. It only reads:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic current
cd ..
```

Lines that start with `INFO` are normal.

| Result | Meaning |
|---|---|
| A revision with `(head)`, such as `0002 (head)` | The database is up to date. You do not need the migration command. |
| No error, and no revision or one without `(head)` | A migration is missing. Run the migration command. |
| An error | This does not mean that a migration is missing. Fix the error first, then run the command again. |

`alembic current` uses your settings without checking the target database. `(head)` therefore describes only the database to which the command actually connected.

**Do not use `alembic upgrade` or `alembic downgrade` on the development database.** Apply migrations only with `python -m app.migrate_development`, as shown above, because it checks its target first. The Alembic commands do not check which database it changes. A downgrade also deletes data: `alembic downgrade base` removes the seven application tables and everything in them.

### Add sample data

This command is optional and needs the tables:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed
cd ..
```

- It adds invented data for two sample users and prints how many rows it added to each table.
- Running it again adds only missing sample rows, including deleted ones. It never changes or deletes existing rows.
- Each sample subscription has a marker in its notes, such as `[seed:ana-video]`. Keep it there. Without it, the command adds the subscription again. If you copy it to another subscription of the same user, the command stops.
- The command also stops if the email of a sample user belongs to an account that it does not recognize as a sample user.
- Nobody can log in as a sample user, because these accounts have no valid password. The pages therefore never show this data.
- The dates are calculated when a row is added. They become outdated, and running the command again does not renew them.

### Safety checks of both commands

Before they change anything, both commands check that:

- The database is named `subtrack`.
- The host is `127.0.0.1` or `localhost`. The commands always connect to `127.0.0.1`.
- No environment variable is set whose name starts with `PG`, such as `PGHOSTADDR`. It could redirect the connection, so the commands refuse to connect.

If a check fails, the command names it and changes nothing. There is no option to skip the checks. Correct the settings instead of changing the code or using another command.

**The checks do not guarantee that the PostgreSQL server is on this computer.** They do not check the port. If the port in `POSTGRES_PORT` is forwarded to another server with a database named `subtrack`, the commands would change that database. Never use them while the port is forwarded. They are intended only for this project's local Docker database and are not safe for remote databases.

| Exit code | Meaning |
|---|---|
| `0` | The command succeeded. |
| `1` | The command refused or failed. The message says what happened. |

A failure before the final commit is undone. The commit is the moment when PostgreSQL saves all changes. In rare cases, the changes were saved but the command did not finish normally. The message then says so.

### If the result is uncertain

If the connection is lost or you press `Ctrl+C` during the commit, PostgreSQL may have saved everything or nothing. Check the database before you try again if the command reports an uncertain result, or if the connection was lost while it was running. Start the database first.

- **Migration command:** Run `alembic current`, as described above.
- **Seed command:** Count the sample users. This only reads:

  ```powershell
  docker compose exec db psql -U subtrack -d subtrack -c "SELECT count(*) FROM users WHERE email IN ('seed.ana@example.com', 'seed.ben@example.com');"
  ```

  If neither sample user existed before the run, `2` means that everything was saved, and `0` means that nothing was saved. If a sample user already existed, or the result is `1`, the number does not show whether the last run was saved. An error does not mean `0`, so fix it first.

  Afterwards, you can safely run the seed command again, because it adds only missing rows and changes no existing ones.

## Tests and production build

Run all backend tests:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ..
```

This needs the installed packages, `.env`, Docker Desktop and the running database. Without PostgreSQL, it fails on purpose, so that missing database tests are noticed.

Run only the tests that need no database. They need only the installed packages:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest --ignore=tests/database
cd ..
```

The database tests use a separate database named `subtrack_test`, which they create themselves. They do not use the data in `subtrack`.

- **Every run with database tests deletes everything in `subtrack_test`.** Never keep data there.
- **Never start two runs at the same time. Nothing prevents this automatically, and they can disturb each other.** This applies to runs with database tests.
- **Do not run the database tests while the port in `POSTGRES_PORT` is forwarded to another server.** The tests do not check the port. Even with the host `127.0.0.1` or `localhost`, they do not guarantee that the server is on this computer. They could create `subtrack_test` on the other server or delete everything in it.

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

The message names the missing setting in small letters, such as `session_cookie_secure`. Copy its line from `.env.example` to `.env` and adjust the value if necessary.

### A port is already in use

Close the other program that uses the port. SubTrack uses these ports:

| Port | Used by |
|---|---|
| 5432 | Database |
| 8000 | Backend |
| 5173 | Frontend |

### The browser cannot open `http://127.0.0.1:5173`

Open <http://localhost:5173> instead.

### The page says that the backend cannot be reached, but the backend is running

Check that `frontend/.env` contains `VITE_API_URL=/api` and that the backend uses port 8000. After changing `frontend/.env`, restart the frontend.

### Login or registration fails, although the backend and database are available

The message in the form helps to find the cause:

| Message | Solution |
|---|---|
| The backend cannot be reached. Try again later. | `frontend/.env` probably still contains the old address `http://127.0.0.1:8000`. Change the line to `VITE_API_URL=/api` and restart the frontend. |
| The backend cannot be reached or is not working correctly. Try again later. | This message can have several causes. One possible cause is a missing migration. Check this as described in [Create or update the tables](#create-or-update-the-tables). If one is missing, apply it with `python -m app.migrate_development`. Otherwise, look for an error in the backend terminal. |
| This website may not send this request. | `CORS_ORIGINS` in `.env` must contain `http://localhost:5173`, as in `.env.example`. Correct it and restart the backend. For the API documentation page, see [Allow the documentation page](#allow-the-documentation-page-optional). |

### A change in `frontend/.env` has no effect

Stop the frontend with `Ctrl+C` and start it again.

### The database is running, but the page says it is unavailable

The password in `.env` may differ from the one in PostgreSQL. Follow the steps below to set a new one.

### `No module named alembic` or `No module named 'argon2'`

Install the backend packages again, as described in [Install the backend packages](#3-install-the-backend-packages).

### The migration or seed command refuses its target

The message starts with `Refused:` and names the failed check.

1. Compare `POSTGRES_DB` and `POSTGRES_HOST` in `.env` with `.env.example`.
2. Check whether a variable in the terminal overrides them. This command shows only names, never values:

   ```powershell
   Get-ChildItem Env: | Where-Object { $_.Name -like 'POSTGRES_*' -or $_.Name -like 'PG*' } | Select-Object -ExpandProperty Name
   ```

   Closing and reopening the terminal removes variables set only in the old terminal session. User-level and system-level environment variables remain set and must be removed from Windows environment settings. No variable whose name starts with `PG` may be set.

### The migration or seed command could not connect to PostgreSQL

Start Docker Desktop and the database. If the database is running, the password in `.env` may be wrong. See [Change the database password](#change-the-database-password).

### The connection is lost while the migration or seed command is running

Treat the result as uncertain and follow [If the result is uncertain](#if-the-result-is-uncertain) before you try again.

### The migration command fails for another reason

Read the message. It says whether the changes were undone, were saved, or whether the result is uncertain. Do not run a downgrade and do not delete the database.

### The seed command stops with a database error

Check with `alembic current` whether the tables have been created.

### The seed command stops because of a marker or a sample user

Undo your change to the sample data. Do not change an account that is not a sample user.

### The database tests cannot reach PostgreSQL

Start the database, or run only the tests that need no database.

### The database tests refuse the configured target

`POSTGRES_HOST` must be `127.0.0.1` or `localhost`. `POSTGRES_DB` must not be `subtrack_test` or `postgres`. Restore the example values of both settings, then check for overriding variables with the command under [The migration or seed command refuses its target](#the-migration-or-seed-command-refuses-its-target). Do not change or bypass the checks.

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
- Use `SESSION_COOKIE_SECURE=false` only on your own computer, never for a published website.
- Allow the address of the API documentation page in `CORS_ORIGINS` only on your own computer.
- Do not share the value of the cookie `subtrack_session`. Anyone who has it can use your account until you log out or the login expires.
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

To list the names of overriding variables, use:

```bash
env | cut -d= -f1 | grep -E '^(POSTGRES_|PG)'
```

On macOS, a few tests may fail because the address `127.0.0.2` is not available by default. This command adds it until the next restart:

```bash
sudo ifconfig lo0 alias 127.0.0.2
```

These two commands have not been tested either.
