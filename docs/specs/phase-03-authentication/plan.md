# Phase 3 – Authentication and Authorization: Implementation Plan

**Status:** Approved on 2026-12-29

This plan implements `requirements.md`. References such as R12 point to that file, and checks such as V3 refer to `validation.md`.

## How the groups are worked through

- Groups are completed in order, and each finished group is marked with ✅.
- Each group starts only after the human developer's approval. The approval of this plan does not include any group.
- After each group, Claude explains the changes, shows the test results and stops.
- The human developer handles all Git operations.
- The symbol ⏸ marks a point where work stops until the human developer has acted.

| Group | Content | Changes the development database `subtrack`? |
|---|---|---|
| 1 | Specification and roadmap | No |
| 2 | Hashing package and new setting | No |
| 3 | Table `sessions` and migration `0002` | No, only `subtrack_test` |
| 4 | Passwords and sessions | No |
| 5 | API endpoints and current user | No |
| 6 | Apply `0002` to `subtrack` | **Yes, separate approval** |
| 7 | Frontend | No. The manual tests create accounts. |
| 8 | README | No |
| 9 | Final validation and handover | No |

## Packages

| Package | Version | Compatibility |
|---|---|---|
| `argon2-cffi` | `25.1.0` | pip finds ready-made files for Python 3.14 on Windows. It also installs three small helper packages. |
| `react-router` | `8.5.5` | Needs React 19.2.7 or later and Node.js 22.22 or later. The project uses React 19.3.1 and Node.js 26.15.1. |

The versions were looked up on 2026-12-29 without installing them. The installation and the TypeScript build must confirm the compatibility. If there is a problem, work stops, and Claude does not choose another version independently.

## Group 1 – Specification and roadmap ✅

1. The human developer creates the branch `feature/phase-3-authentication` from `main`.
2. Create `requirements.md`, `plan.md` and `validation.md` in `docs/specs/phase-03-authentication/`. ⏸ The human developer reviews and commits them.
3. After a separate approval, update the roadmap as described in R42. ⏸ The human developer commits this separately.

**Checks:** V1

## Group 2 – Hashing package and new setting ✅

1. Add `argon2-cffi==25.1.0` to `backend/requirements.txt` and install it.
2. Add `session_cookie_secure` to `backend/app/config.py`, and `SESSION_COOKIE_SECURE=false` to `.env.example` and the test settings.
3. ⏸ The human developer adds `SESSION_COOKIE_SECURE=false` to `.env`. From then on, the backend, the database commands and the database tests need it.

**Checks:** V2

## Group 3 – Table `sessions` and migration `0002` ✅

1. Add the model `UserSession` for the table `sessions` to `backend/app/models.py`. The name avoids confusion with SQLAlchemy's own `Session`.
2. Write `backend/migrations/versions/0002_create_sessions.py` by hand. It creates only this table, its rules and the index `ix_sessions_user_id`. The downgrade removes only this table.
3. ⏸ The human developer reviews the migration file before any test uses it.
4. Extend the expected schema and the tests that expect six tables or revision `0001`.
5. Add tests for the rules of the table, for deleting a user, and for going from `0001` to `0002` and back while existing rows stay the same.
6. All migration tests use the existing checked connection to `subtrack_test`. `subtrack` is never downgraded, in this or any other group.

`0001_create_schema.py` is not touched.

**Checks:** V3

## Group 4 – Passwords and sessions ✅

| File | Responsibility |
|---|---|
| `backend/app/services/passwords.py` (new) | Hashes and checks passwords |
| `backend/app/services/auth.py` (new) | Registers, logs in, logs out and finds the user of a session |
| `backend/app/database.py` | One small function, `database_session`. It combines the existing engine, connection pool and `time_limit` with SQLAlchemy's `Session`. No second engine or pool is created. |

```python
@contextmanager
def database_session(engine: Engine) -> Iterator[Session]:
    """Save all changes in this block together, or none of them."""
    with time_limit(SESSION_TIMEOUT_SECONDS), Session(engine) as session, session.begin():
        yield session
```

- **Argon2id settings:** 19 MiB of memory, 2 rounds and 1 thread. This is a minimum recommended by OWASP. The package's default uses 64 MiB per login, which could need too much memory if many people log in at once.
- **Unknown email or invalid stored hash:** the password is checked against a fixed dummy hash, so that these cases also take the time of a hash calculation.
- **Duplicate emails:** the database's unique rule decides. This also works for two registrations at the same moment.
- **Expiry:** PostgreSQL's clock sets and checks it, so only one clock matters.
- **Error messages:** SQLAlchemy normally includes the values of a failed query. `hide_parameters=True` switches this off, so that emails and hashes do not reach the log this way.

**Order of a registration**

1. Check the input.
2. Hash the password without a database connection.
3. In one transaction: create the user, delete the session of the submitted cookie if there is one, and create the new session.
4. Send the new cookie only after everything has been saved.

**Order of a login**

1. Check the input.
2. Read the stored hash and return the connection.
3. Check the password without a database connection.
4. In one transaction: delete the session of the submitted cookie if there is one, delete the user's expired sessions, and create the new session.
5. Send the new cookie only after everything has been saved.

If any step fails, the transaction is undone, and the old session stays valid (R12).

**Checks:** V4, V5, V7

## Group 5 – API endpoints and current user ✅

| File | Responsibility |
|---|---|
| `backend/app/schemas.py` (new) | Checks the input and defines the response with `id` and `email` |
| `backend/app/dependencies.py` (new) | `get_current_user` for all protected endpoints, and the `Origin` check |
| `backend/app/routes/auth.py` (new) | The four endpoints and the cookie |
| `backend/app/main.py` | Adds the endpoints, the `Origin` check for all routes, and the safe `422` and `503` responses |

`get_current_user` returns only the ID and email of the logged-in user. Phase 4 uses this ID in every query.

**Checks:** V4 to V7

## Group 6 – Apply `0002` to `subtrack` ✅

1. All backend tests have passed, and the files are committed.
2. ⏸ The human developer separately approves applying the migration.
3. Record the row counts and fingerprints of the six tables, and check the login to the right database.
4. Run `python -m app.migrate_development` once.
5. Compare the six tables again and check that `sessions` is empty.

If the result is unexpected, work stops. The command is not repeated, and no downgrade is run. This upgrade is the only migration that `subtrack` receives in this phase.

**Checks:** V8

## Group 7 – Frontend ✅

1. Install `react-router` and add the proxy to `frontend/vite.config.ts`.
2. Change `VITE_API_URL` to `/api` in `frontend/.env.example`. ⏸ The human developer makes the same change in `frontend/.env`.
3. Move the availability message into its own component. `health.ts` stays the same.
4. Add `api/auth.ts`, one place that knows the login status, and the three pages.
5. Error messages come from the backend's answer. The backend alone decides whether a password is long enough.
6. ⏸ The human developer tests the pages in the browser.

**Checks:** V9

## Group 8 – README ✅

Update the README with the new settings, the update steps, the seven tables, account creation, the new files in the project structure and troubleshooting. One entry covers the case that `frontend/.env` still contains the old address.

**Checks:** V10, the part for the README

## Group 9 – Final validation and handover ✅

1. Run all checks in `validation.md`. Applying the migration to `subtrack` is not repeated.
2. Record the results after the human developer's approval.
3. Provide the handover report required by `CLAUDE.md` and the text of the pull request.

**Checks:** V1 to V11

## Points to know

- **Tests that really save data:** almost all database tests undo their changes. The test with two simultaneous registrations must save data in `subtrack_test` and deletes it again afterwards.
- **Accounts from the manual tests** stay in `subtrack`. The comparison of the existing data therefore takes place directly before and after the migration, not at the end of the phase.
- **Switching back to `main` after Group 6:** the application still works there, but `alembic current` reports an error, because `main` does not know revision `0002`. This ends with the merge.
- **Port of the database:** the tests do not check it. `POSTGRES_PORT` must not be forwarded to another server while the database tests or the migration command run.
