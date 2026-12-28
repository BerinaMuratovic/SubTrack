# Phase 2 – Database Schema: Implementation Plan

**Status:** Implemented and validated on 2026-12-28. Phase 2 is complete only after its pull request has been merged.

**Approved so far:** Unless stated otherwise, these approvals apply only to the instructions. All nine groups of this plan are complete.

- **Group 1:** plan approved on 2026-12-27.
- **Group 2:** plan approved on 2026-12-27.
- **Group 3:** plan approved on 2026-12-27. Step 1 was revised afterwards to specify `GENERATED ALWAYS AS IDENTITY` (D19), and the revised plan was approved on 2026-12-27. The group was revised again to add a shorter name for one unique rule, the complete list of names and two additional checks, and this revision was approved on 2026-12-27. These approvals covered only the documentation. The implementation of Group 3 was approved separately on 2026-12-27 and completed on 2026-12-27. The V2a validation was completed afterwards and passed on 2026-12-27. The implementation approval does not authorize Group 4 or any later group.
- **Group 4:** plan approved on 2026-12-27, including the revision ID `0001`. The migration file was generated, reviewed and separately approved on 2026-12-28. This approval does not authorize Group 5 or any later group. Applying the migration to the development database needs a separate approval in Group 7.
- **Group 5:** plan approved on 2026-12-27. It was revised afterwards, and the revised plan was approved on 2026-12-27. These approvals covered only the documentation. The implementation was approved separately on 2026-12-28. During its review, a security correction was found necessary: refusing `PGHOSTADDR` and always connecting to `127.0.0.1`. The correction, including the matching changes to this plan and to V6, was approved separately and implemented on 2026-12-28. The checks for Group 5 passed on 2026-12-28. `test_rebuild.py` was written, but it was not run in Group 5. The review required before its first run and the run itself followed in Group 7. These approvals do not authorize Group 6, Group 7, applying the migration, adding seed data or any later implementation.
- **Group 6:** plan approved on 2026-12-27, after it was expanded and revised, including the tests M5a and M5b. This approval covered only the documentation. The following steps were each approved separately and completed on 2026-12-28: writing the tests, a correction that makes failed schema comparisons list every difference, checking that the test files load, and running the tests for V3, V4 and V5. M1, M2 and M5a run a downgrade in `subtrack_test`, so they were approved and run separately from the other tests of V3. The human developer compared `expected_schema.py` with the requirements and confirmed that it matches. All 200 tests passed on 2026-12-28, and the migration needed no correction. These approvals do not authorize Group 7, applying the migration to the development database `subtrack`, adding seed data or any later implementation.
- **Group 7:** plan approved on 2026-12-27. Step 5 was revised afterwards to specify the order of the tests, and the revised step was approved on 2026-12-27. This covers only the documentation. Implementing the group, applying the migration (checkpoint 1) and running the seed command (checkpoint 2) each need their own approval. The connection rules were revised afterwards: both commands refuse `PGHOSTADDR` before connecting and always connect to `127.0.0.1`. This revision was approved on 2026-12-28 and covers only the documentation. The group was revised again: the upgrade and Alembic's check share one tested transaction, failures before and during the commit are distinguished, and the test order and protection were clarified. This revision was approved on 2026-12-28 and covers only the documentation. The following steps were each approved separately and completed on 2026-12-28: the implementation, a correction of the port protection in two test files, a correction of `disconnect_clients()` in `fake_postgres.py` after two failed tests, running the tests, applying the migration (checkpoint 1) and running the seed command twice (checkpoint 2). All 490 tests passed. The results are recorded in V3, V6 and V7. These approvals do not authorize Group 8 or any later group.
- **Group 8:** plan approved on 2026-12-27, after it was expanded and revised. This covers only the documentation. The following steps were each approved separately and completed on 2026-12-28: the changes to `README.md`, a more precise explanation of how to remove overriding variables, running the checks in V8, and adding one missing statement that V8 requires. The results are recorded in V8. These approvals do not authorize Group 9.
- **Group 9:** steps 1 to 4 of the final validation were approved together, and steps 5 to 10 each separately. All checks passed on 2026-12-28. The backend part of step 8 was repeated after a separate approval, because a mistake in Claude's script had skipped the health check. The results and approvals are recorded at the end of `validation.md`. These approvals do not authorize pushing the branch, creating or merging the pull request, or marking Phase 2 as complete in the roadmap.

**Needs fresh approval:** An approval above does not cover later revisions. No approved group currently has unapproved revisions.

**Not approved yet:** No group of this plan is waiting for approval. Pushing the branch, the pull request and its merge are not covered by the approvals above.

This plan implements the approved `requirements.md`. Groups are completed in order, and each finished group is marked with ✅. Checks such as V3 refer to `validation.md`.

## New package

| Backend package | Version | Purpose |
|---|---|---|
| `alembic` | 1.20.1 | Creates and changes the database schema through migrations |

This is the newest release (October 2026). Its published requirements are Python 3.10 or later and SQLAlchemy 2.0 or later, and it lists Python 3.14 as supported. Its changelog contains fixes for SQLAlchemy 2.1. It was installed in Group 2, and V2 confirmed that it works with the existing setup.

Alembic also installs `Mako`, which fills in the template for new migration files, and `MarkupSafe`, which Mako needs.

## Planned structure

```text
backend/
├── requirements.txt             modified: Alembic
├── alembic.ini                  Alembic settings, without credentials
├── migrations/
│   ├── env.py                   connects Alembic to the settings and models
│   ├── script.py.mako           template for new migrations
│   └── versions/
│       └── 0001_create_schema.py
├── app/
│   ├── connection_checks.py     checks the database name and address of a connection
│   ├── database.py              modified: one comment (D8)
│   ├── migrate_development.py   checks the target and applies migrations to it
│   ├── models.py                describes the six tables
│   └── seed.py                  checks the target and adds sample data
└── tests/
    ├── conftest.py              modified: pytester
    ├── fake_postgres.py         modified: address, database name, refused login, missing database, recording, COMMIT and dropped connections
    ├── safe_test_database.py    opens checked connections for the database tests
    ├── test_connection_checks.py  tests the protection without PostgreSQL
    ├── test_migrate_development.py  tests the migration command without PostgreSQL
    ├── test_models.py           checks that all six models are registered
    ├── test_seed_target.py      tests the D18 checks without PostgreSQL
    └── database/                tests that need PostgreSQL
        ├── conftest.py          prepares subtrack_test
        ├── expected_schema.py   describes the schema required by the specification
        ├── helpers.py           valid sample rows and the check for expected errors
        ├── test_apply_migrations.py  tests the migration function
        ├── test_isolation.py
        ├── test_rebuild.py      proves that a failed rebuild is undone
        ├── test_migrations.py
        ├── test_rules.py
        ├── test_relationships.py
        └── test_seed.py
```

## Main design choices

| Topic | Choice | Reason |
|---|---|---|
| Models | One file, `models.py` | Six small tables that belong together are easier to read in one place. |
| Relationships in Python | All are read-only (`viewonly=True`). Code sets the ID columns, such as `category_id`, directly. | A writable relationship could copy a category's `user_id` into a subscription, or empty `user_id` when a category is deleted. Read-only relationships cannot do this (R16). |
| Names | Every constraint and index gets an explicit name | Alembic's automatic names could be the same for two foreign keys that start with `user_id`. |
| Test isolation | Each test runs in a transaction that is undone | Tests stay independent without deleting data (R35). |
| Tests without PostgreSQL | Database tests are in their own folder, which the second command skips | No test has to be marked individually (D15). |

Read-only relationships have two consequences. A parent row must be saved before its `id` can be used, and Python objects that are already loaded must be refreshed after PostgreSQL changes them.

## Verifying the connection address (D18, step 5)

### Findings

`conn.info.hostaddr` is suitable. It was examined on 2026-12-27 with the installed packages:

| Question | Result |
|---|---|
| Which versions are installed? | Psycopg 3.3.11 with its own libpq 18.4. libpq is PostgreSQL's client library. |
| Which version is required? | libpq 12 or later. |
| Does Psycopg report support? | Yes, `psycopg.capabilities.has_hostaddr()` returns `True`. It checks both the libpq in use and the one Psycopg was built with. |
| What does it return? | PostgreSQL documents it as the server IP address of the active connection. It is empty if the address is unknown or the connection uses a Unix socket. |
| What happens on a closed connection? | Psycopg raises `OperationalError`. |

A temporary experiment outside the project used the existing `create_database_engine` with fake servers on this computer. It did not connect to PostgreSQL. `getpeername` is the operating system's own answer for the open socket.

| Configured host | `PGHOSTADDR` | `info.host` | `info.hostaddr` | `getpeername` |
|---|---|---|---|---|
| `127.0.0.1` | – | `127.0.0.1` | `127.0.0.1` | `127.0.0.1` |
| `localhost`, server on IPv4 | – | `localhost` | `127.0.0.1` | `127.0.0.1` |
| `localhost`, server on IPv6 | – | `localhost` | `::1` | `::1` |
| `127.0.0.1` | `127.0.0.2` | `127.0.0.1` | `127.0.0.2` | `127.0.0.2` |
| `localhost` | `127.0.0.2` | `localhost` | `127.0.0.2` | `127.0.0.2` |

The last two rows show why the check is needed. The environment variable `PGHOSTADDR` silently redirects the connection, while the configured host and `info.host` still look correct. Only `hostaddr` reveals the real target.

### Proposed approach

Before connecting, the command refuses if any environment variable is set whose name starts with `PG`. This includes `PGHOSTADDR`, even with a local address. Other variables, such as `PGOPTIONS`, could change how PostgreSQL behaves in this session. The message may contain the name of the variable, but never its value. It then always connects to `127.0.0.1`, so `localhost` is not looked up. Otherwise, another server could receive the login before the connection is refused.

After connecting, the command independently checks the open Psycopg connection:

1. If `has_hostaddr()` is not true, refuse.
2. Read `info.hostaddr`. If this raises a Psycopg error, refuse.
3. If the value is not exactly `127.0.0.1` or `::1`, refuse. This includes an empty value.

This is a list of allowed values, so anything unknown is refused ("fail closed"). The check never falls back to `info.host` or the configured host. An unusual form such as `::ffff:127.0.0.1` is also refused, although it is local.

`hostaddr` is the address that libpq used to open the connection, not a new question to the operating system. Reading `getpeername` directly is possible, but Python would have to take temporary control of a socket that belongs to libpq. Both gave the same result in every case, so the simpler documented property is proposed.

The seed command and the test setup share the code of the name and address checks, in `connection_checks.py`. Each caller states which database name it expects, so the seed command accepts only `subtrack` and the test setup never does. The seed command's approved database name and hosts remain constants in `seed.py`.

The limitation in section 4.1 of the requirements still applies: a forwarded local port also appears as `127.0.0.1`.

### Tests

These tests are in `test_seed_target.py` and need no PostgreSQL. They run the complete command. The function that adds rows is replaced, so that each test can prove whether it was called.

| Situation | Expected result |
|---|---|
| Approved database and host, with a fake server on `127.0.0.1` | Rows are added, exit code `0` |
| A required setting is missing | Refused without connecting |
| Wrong database name, including `subtrack_test` and `SubTrack` | Refused without connecting, with exactly the message below the table |
| Wrong database name, wrong host and a `PG*` variable at the same time | Refused without connecting. The message names only the database name. After the name is corrected, it names the host, and after the host is corrected, the `PG*` variable |
| Wrong host, including `0.0.0.0` and `127.0.0.1.example.com` | Refused without connecting |
| Server cannot be reached | Refused, with only one server tried |
| Server refuses the login (its error contains the username) | Refused, nothing added, and a safe message without the username |
| Server reports another database name | Refused, nothing added |
| Host is `127.0.0.1`, but `PGHOSTADDR` leads to a fake server on `127.0.0.2` | Refused without connecting. The fake server confirms that it was not contacted |
| `PGHOSTADDR` is set to `127.0.0.1` | Refused without connecting |
| Another `PG*` variable is set, such as `PGOPTIONS` or `PGSERVICE` | Refused without connecting, and its value is not shown |
| Configured host is `localhost` | Connects to `127.0.0.1` without looking up the name |
| The check before connecting is switched off in the test, and the connection is really redirected to `127.0.0.2` | Refused by the address check, nothing added |
| `hostaddr` is empty, not local, unsupported or raises an error (simulated) | Refused, nothing added |
| Adding rows fails, or the command notices a lost connection before the commit has started | Everything is undone, exit code `1`, and `COMMIT` was not sent |
| The connection is lost before the commit, but the command notices it only during the commit | Exit code `1`. The message says that the result is uncertain |
| An unexpected error occurs before the commit | Everything is undone, exit code `1`. Only the type of the error is shown |
| The connection is lost after the server has received `COMMIT`, but before it confirms it | Exit code `1`. The message says that the result is uncertain. It does not say that everything was undone or saved |
| The check directly before the commit finds a failed transaction or a lost connection | `COMMIT` is not sent, exit code `1`, and the message says that everything was undone |
| Directly before the commit, the transaction has ended unexpectedly or its state is not clear | `COMMIT` is not sent, exit code `1`, and the message says that the result is uncertain |
| An error occurs after the confirmed commit | Exit code `1`. The message says that the changes were saved, and not that anything was undone |
| `Ctrl+C` before, during or after the commit | Exit code `1`. The message says undone, uncertain or saved, in this order |
| Environment variables name another target | The approved target stays the same, and the command refuses |

Every refusal ends with exit code `1` and names the failed check. The output must not contain the username, password, address or rejected value. For a wrong database name, the complete output of both commands is `Refused: POSTGRES_DB is not the approved database name. Nothing was changed.`

On macOS, `127.0.0.2` is not available by default, so the redirection test may need an extra setup step there.

## Group 1 – Specification and Phase 1 notes ✅

**Result:** The documentation describes the actual project before implementation starts (R40).

1. With approval, commit the three Phase 2 specification files.
2. In the roadmap, mark Phase 1 as complete with ✅ in both the status line and the progress table, and mark Phase 2 as in progress.
3. In the README, replace the outdated Phase 1 status and remove the note about the unmerged feature branch.
4. With approval, commit `docs/roadmap.md` and `README.md` together in one commit, separate from the specification commit in step 1.

**Files modified:** `docs/roadmap.md`, `README.md`

**Checks:** V1

## Group 2 – Alembic setup ✅

**Result:** Alembic works with the existing settings.

1. Add `alembic==1.20.1` to `requirements.txt`, install it and run `pip check`. If it is not compatible, stop and discuss another version.
2. Create `alembic.ini` without a database address.
3. Create `env.py`. It normally uses `Settings` and `create_database_engine`. If the tests provide a connection, it uses only that connection and does not load the settings.
4. Keep existing loggers active, because Alembic's standard template would switch them off and affect other tests.
5. In `database.py`, change the comment about the 0.5-second pool limit from Phase 2 to Phase 3 (D8). The value stays the same.

**Note:** In this group, `env.py` is configured to use the existing settings and database engine, as described in step 3. It does not know any models yet, because `models.py` does not exist. Group 3 completes this by registering the model metadata. No migration is generated or applied in Group 2.

**Files created:** `backend/alembic.ini`, `backend/migrations/env.py`, `backend/migrations/script.py.mako`

**Files modified:** `backend/requirements.txt`, `backend/app/database.py`

**Checks:** V2

## Group 3 – Models ✅

**Result:** Python describes all six tables.

1. Create the six models with the columns, types and default values from R1 to R6. Every `id` column uses `GENERATED ALWAYS AS IDENTITY` (D19), which is `Identity(always=True)` in SQLAlchemy. `subscription_reminder_rules` has no `id`, because its primary key consists of two other columns.
2. Add the foreign keys, unique rules, `CHECK` constraints and indexes from R8 to R21.
3. Name them as follows:

   | Kind | Pattern | Example |
   |---|---|---|
   | Primary key | `pk_<table>` | `pk_users` |
   | Foreign key | `fk_<table>_<target>` | `fk_subscriptions_category` |
   | Unique rule | `uq_<table>_<columns>` | `uq_reminder_rules_user_id_days_before` |
   | Check | `ck_<table>_<rule>` | `ck_subscriptions_price_finite_non_negative` |
   | Index | `ix_<table>_<columns>` | `ix_subscriptions_user_id_next_renewal_date` |

   **Exception:** The unique rule of `reminder_notifications` is named `uq_reminder_notifications_subscription_renewal_days`. The name from the pattern would have 66 characters, but PostgreSQL allows only 63.

   These are all names. The models must use exactly these names, and the generated SQL, the migration and the schema tests in Group 6 must contain the same ones:

   | Kind | Names |
   |---|---|
   | Primary keys | `pk_users`, `pk_categories`, `pk_subscriptions`, `pk_reminder_rules`, `pk_subscription_reminder_rules`, `pk_reminder_notifications` |
   | Foreign keys | `fk_categories_user`, `fk_subscriptions_user`, `fk_subscriptions_category`, `fk_reminder_rules_user`, `fk_subscription_reminder_rules_subscription`, `fk_subscription_reminder_rules_reminder_rule`, `fk_reminder_notifications_subscription` |
   | Unique rules | `uq_users_email`, `uq_categories_user_id_id`, `uq_subscriptions_user_id_id`, `uq_reminder_rules_user_id_id`, `uq_reminder_rules_user_id_days_before`, `uq_reminder_notifications_subscription_renewal_days` |
   | Unique index (R12) | `uq_categories_user_id_lower_name` |
   | Checks for `users` | `ck_users_email_lowercase`, `ck_users_email_format`, `ck_users_password_hash_not_blank` |
   | Check for `categories` | `ck_categories_name_not_blank` |
   | Checks for `subscriptions` | `ck_subscriptions_service_name_not_blank`, `ck_subscriptions_price_finite_non_negative`, `ck_subscriptions_currency_format`, `ck_subscriptions_billing_cycle_allowed`, `ck_subscriptions_status_allowed`, `ck_subscriptions_active_has_renewal_date` |
   | Check for `reminder_rules` | `ck_reminder_rules_days_before_range` |
   | Checks for `reminder_notifications` | `ck_reminder_notifications_days_before_range`, `ck_reminder_notifications_status_allowed`, `ck_reminder_notifications_sent_at_matches_status` |
   | Indexes (R21) | `ix_subscriptions_user_id_next_renewal_date`, `ix_subscriptions_user_id_category_id`, `ix_subscription_reminder_rules_user_id_reminder_rule_id` |

4. Add read-only relationships for R7.
5. Let SQLAlchemy set `updated_at` when a row is edited (D16).
6. Complete `env.py` from Group 2, so that Alembic knows the models. Metadata is SQLAlchemy's collection of all table descriptions:
   1. Import the SQLAlchemy models into `env.py`.
   2. Set `target_metadata` to the project's SQLAlchemy metadata.
   3. Confirm that the metadata contains all six tables before Group 4 uses autogeneration. Alembic would leave a missing table out of the migration without an error.
7. Add a test for step 6.3 in `test_models.py`. It imports `app.models` and checks that `Base.metadata` contains at least these six tables: `users`, `categories`, `subscriptions`, `reminder_rules`, `subscription_reminder_rules` and `reminder_notifications`. Additional tables do not cause the test to fail, because later phases may add their own. `Base` is the class that all models are built on. The test only reads the Python descriptions, so it does not need PostgreSQL.

**Files created:** `backend/app/models.py`, `backend/tests/test_models.py`

**Files modified:** `backend/migrations/env.py`

**Checks:** V2a. The more comprehensive tests of the tables and relationships follow in Group 6 with V4.

V2a also contains two additional checks. They create no files and change no database:

1. **Generated SQL, without a database connection:** SQLAlchemy checks all relationships and generates the PostgreSQL commands `CREATE TABLE` and `CREATE INDEX` for the six tables. The commands are only displayed and never executed. The columns, constraints and indexes are compared with the requirements, and all names with the list in step 3.
2. **`alembic current`, which only reads:** This proves that the modified `env.py` works. It must show no revision, and the development database must still contain no tables, not even `alembic_version`.

## Group 4 – First migration ✅

**Result:** One reviewed migration file describes how to create and remove the complete schema. It has not been applied to any database yet.

1. With the development database running and still without tables, generate the draft once:

   ```text
   alembic revision --autogenerate --rev-id 0001 -m "create schema"
   ```

   The expected file is `0001_create_schema.py`. Without `--rev-id`, Alembic would use a random ID. V3 contains the complete PowerShell commands.
2. Confirm that none of the six application tables exists in the development database. Only Alembic's own empty table `alembic_version` is expected, as explained below.
3. Compare the draft with the requirements line by line, especially the expression index (R12), `ON DELETE SET NULL (category_id)` (R13) and every `CHECK` constraint. Correct the draft where necessary.
4. Check that the downgrade removes everything in the correct order.
5. Explain the finished migration to the human developer and obtain approval before Group 5 uses it.

### Effect on the development database

Autogeneration compares the models with the database and writes the differences to a file. It does not create the six application tables.

It does create the empty table `alembic_version`, in which Alembic later records the applied migration. This was verified on 2026-12-27 in the source code of Alembic 1.20.1:

- Before comparing, Alembic creates this table if no migration is recorded, unless a command forbids changes.
- `alembic current` forbids changes, so the check in V2 creates nothing. `alembic revision --autogenerate` does not forbid them.
- The table is kept if `env.py` commits its transaction, as Alembic's standard template does. Group 2 follows this pattern.

Alembic was not installed and `env.py` did not exist at that time, so the command itself has not been run. Step 2 confirms the behavior with the actual configuration. The table is harmless, and applying the migration needs it anyway.

### What follows in later groups

| Group | Work on the migration |
|---|---|
| 4 | Generate and review the file, and obtain approval |
| 5 | Prepare `subtrack_test`, where the setup applies the migration |
| 6 | Test building, downgrading and rebuilding the schema in `subtrack_test` |
| 7 | After successful tests and explicit approval, apply the migration to the development database |

**Files created:** `backend/migrations/versions/0001_create_schema.py`

**Checks:** V3, only the part for Group 4

## Group 5 – Test database ✅

**Result:** Database tests have a safe, separate database.

### Connections

The test setup uses two connections. Their database names are fixed in the test code. The name `subtrack`, which the seed command approves, is not used here.

| Connection | Expected database | Used for |
|---|---|---|
| Administrative | `postgres`, which PostgreSQL provides | Only to create `subtrack_test` if it is missing (D13) |
| Test | `subtrack_test` | Emptying, building the schema and running tests |

One helper function opens every connection for the database tests. It accepts only these two names and always performs these checks:

| When | Check | If it fails |
|---|---|---|
| Before connecting | The configured host is exactly `127.0.0.1` or `localhost` | Stop without connecting |
| Before connecting | The environment variable `PGHOSTADDR` is not set, not even to a local address | Stop without connecting |
| After connecting | PostgreSQL reports the expected database name for this connection | Close the connection without changing anything |
| After connecting | `conn.info.hostaddr` is exactly `127.0.0.1` or `::1`, checked as described for D18 | Close the connection without changing anything |

Two protections prevent a redirection before any credentials are sent:

- **`PGHOSTADDR`:** This variable would redirect the connection although the configured host is approved. The helper therefore refuses to connect if it is set.
- **Fixed address:** The helper always connects to `127.0.0.1`, also if the configured host is `localhost`. The name is not looked up, so a changed `hosts` file cannot redirect the connection.

The actual address exists only once a connection is open. Checking it afterwards remains necessary as an additional protection. The helper returns the connection only after all checks have passed. Until then, only SQLAlchemy's and the helper's own read-only queries run.

### Setup steps

These steps run once at the start of a test run that includes database tests:

1. Read the real settings once (D14). Tests outside `tests/database` still never read `.env`.
2. Stop without connecting if the configured development database is named `subtrack_test` or `postgres`. Otherwise, the tests would use the development database.
3. For the rest of the test run, replace the settings in the environment with the invented values from Phase 1 and stop reading `.env`. Code that loads the settings again by mistake then cannot find the development database.
4. Create `subtrack_test` if it is missing, using the administrative connection in autocommit mode:
   1. Open the administrative connection through the helper, which performs all checks above.
   2. Roll back the read-only transaction that SQLAlchemy started for the checks. The checks only performed read-only queries, so no changes need to be committed. SQLAlchemy cannot change the mode while a transaction is active.
   3. Switch only this connection to autocommit mode with `isolation_level="AUTOCOMMIT"`. It is still the same connection that was checked.
   4. Check whether `subtrack_test` exists. If it is missing, run `CREATE DATABASE subtrack_test`.
   5. Close the connection completely, also if an error occurs. It is not kept in a pool or used for anything else.
5. Open the test connection through the helper. It is a new connection with normal transactions.
6. Empty the database and rebuild it. All three operations run in the same transaction on the checked test connection, which always uses normal transaction mode and never autocommit:
   1. Run `DROP SCHEMA public CASCADE`. In PostgreSQL, a schema is a container for tables, and `public` is the standard one. This deletes all tables in `subtrack_test`, including Alembic's `alembic_version`.
   2. Run `CREATE SCHEMA public`, which creates an empty container.
   3. Pass this connection to Alembic, which runs `upgrade head` through it.

   If all three operations succeed, the test setup explicitly commits the transaction. Alembic does not commit a transaction that it did not start, so the test setup is responsible for this. Without the commit, the rebuilt schema would be lost when the connection closes.

   If any operation fails, the whole transaction is rolled back and the tests stop.
7. Give each test a connection from the helper, also without autocommit. Everything the test changes is undone afterwards.

If a check fails, PostgreSQL cannot be reached or it refuses the login, the database tests fail with a clear message (R36). The message names the failed check or the setting to correct. The following rules apply to usernames, passwords, hostnames, IP addresses, port numbers and rejected values, such as a database name:

- **Message:** It contains none of these values.
- **Earlier errors:** No earlier error is attached to it, so both `__cause__` and `__context__` are `None`. An `except` block therefore only remembers a fixed text. The new error is raised after this block has ended, and while no calling function is handling an error. `from None` is not sufficient, because it only hides the earlier error and leaves it attached.
- **Display:** The output of pytest contains none of these values. The error is raised with `pytrace=False`, so that pytest shows only the message.
- **Logging:** `connection_checks.py` and `safe_test_database.py` write no log messages. Logs from other packages at the level `WARNING` or above contain none of these values either.

### Why only the administrative connection uses autocommit

SQLAlchemy normally starts a transaction automatically before the first command. PostgreSQL does not allow `CREATE DATABASE` inside a transaction, so step 4 would fail without autocommit. In autocommit mode, each command takes effect immediately and cannot be undone.

The test connection must therefore never use this mode. Emptying the database, running the migration and the tests all depend on being able to undo changes.

### Why the development database is safe

- A PostgreSQL connection belongs to one database for its whole lifetime, and `DROP SCHEMA` affects only that database. The database is emptied through the same connection that was checked.
- The setup never runs `DROP DATABASE`, and no command contains a database name taken from the settings.
- Tests run Alembic only through a helper that passes the checked connection. When `env.py` receives a connection, it uses only that one and does not load the settings.

The limitation of D18 also applies here: a forwarded local port appears as `127.0.0.1`. In that case, only a database named `subtrack_test` on the other computer could be created or emptied.

### Tests of the protection

These tests are in `test_connection_checks.py` and need no PostgreSQL. For them, the fake server from Phase 1 is extended with a selectable address and database name. It can also refuse a login and report that a database is missing, and it records all received commands. Its default behavior stays the same.

**Protection against the real port:** The settings for tests contain port 5432, which the development database also uses. A fixture in this file therefore runs automatically before every test in it:

1. It runs after the Phase 1 fixture that sets the invented settings. It starts a fake server and sets `POSTGRES_PORT` to its free port.
2. It replaces `psycopg.generators.connect_start`. In Psycopg 3.3.11, `Connection._connect_attempt` and `AsyncConnection._connect_attempt` both call this function to open a connection. If the port is missing or is not the port of the fake server, the replacement raises its own error before a connection is opened. This is not a Psycopg error, so it cannot be mistaken for an unreachable server.
3. It compares with the actual port of the fake server, not with an environment variable. The protection therefore stays active when a test restores the settings, including port 5432. It is removed only after the test.

For an unreachable server, the test stops its fake server and uses the same port. The shared code is in `fake_postgres.py`, so that Group 7 can use it too. It receives the allowed ports. In Group 5, this is only the port of the fake server.

The tests confirm:

- Correct administrative and test connections are accepted.
- A configured host that is not approved is refused without connecting.
- A development database named `subtrack_test` or `postgres` is refused without connecting.
- Any other database name reported by the server is refused, including `subtrack`.
- If `PGHOSTADDR` is set, the connection is refused before any server is contacted.
- `localhost` is not looked up.
- The check after connecting still refuses a connection that was really redirected, and an unusable `hostaddr`.
- After every refusal, the server has received no `CREATE` or `DROP` command.
- `CREATE DATABASE` is sent outside a transaction and only after all checks, and the administrative connection is closed afterwards.
- The test connection does not use autocommit.
- `env.py` uses the connection it receives and does not load the settings.

**Test of the port protection:** `test_only_the_fake_server_port_can_be_reached` must not reach a real server, even if the protection is broken. It therefore replaces the next step with a recorder that counts calls, raises its own error and never opens a connection.

The original `connect_start` calls `pq.PGconn.connect_start`, so the test must replace the attribute `PGconn` of the module `psycopg.pq`. The name `PGconn` in `psycopg.generators` is only a type description. Replacing it would have no effect.

The order of the steps is part of the protection. If one fails, the test stops:

1. Replace `psycopg.pq.PGconn` with the recorder, and confirm that `psycopg.generators.pq.PGconn` is now this recorder.
2. Try the port of the fake server with all four ways to connect: the engine from `database.py`, a plain SQLAlchemy engine, `psycopg.connect` and `psycopg.AsyncConnection.connect`. Each must reach the recorder exactly once, and the fake server must receive no connection. This proves that all four use this path and that the recorder replaces the real connection.
3. Only then, restore the invented settings, including port 5432. Try all four with port 5432 and another port. Try a missing port only with the other three, because the engine from `database.py` always passes a port. Every attempt must end with the error of the protection, and the recorder must receive no further call.
4. For the engine from `database.py`, remove `POSTGRES_PORT` and confirm that `Settings` refuses the missing port before a connection is attempted. The recorder must receive no further call.

The test uses only invented credentials. The asynchronous attempts use `SelectorEventLoop`, because Psycopg refuses the standard event loop of Windows before it reaches the protection.

**Protection in nested pytest sessions:** Some tests start a small pytest session inside the test. It does not see the fixtures of this project, but it uses the same loaded modules, so the port protection stays active. These rules apply:

- Only `runpytest_inprocess()` is used. A separate process would not have the protection.
- The test file loads Psycopg, SQLAlchemy's Psycopg dialect and all tested modules at the top, before a nested session starts.
- The nested session gets its own empty `pytest.ini`, so that it does not find other configuration files.
- Nested tests do not reload modules or start processes.
- The text of nested tests contains none of the invented values. Dummy tests that need them read them from a shared object.

`test_protection_stays_active_in_nested_session` proves this. The recorder from the test above is active, and both the protection and the recorder count their calls. The nested session contains one test that connects in its setup and one that connects in the test itself. Both connect with the engine from `database.py`:

1. **Port of the fake server:** The session reports one error and one failed test. The recorder has counted exactly two calls and the protection has blocked none. If this is not the case, the test stops here.
2. **Port 5432, after restoring the invented settings:** The session again reports one error and one failed test. The protection has blocked exactly two attempts, and the recorder still has only the two calls from before.
3. **After each session:** `psycopg.generators.connect_start` and `psycopg.pq.PGconn` are still the same replacements, and the fake server has received no connection.

**Tests of the error output:** For each kind of refusal, a refused login and an unreachable server, the tests use distinctive invented values. Where the rejected value is fixed, such as `subtrack`, the test uses this value. They check four things separately:

1. **Message:** It describes the problem and contains none of the values.
2. **Earlier errors:** `__cause__` and `__context__` of the error are both `None`.
3. **Display:** A small pytest session runs with `pytester`, a tool included in pytest. The error occurs once in a test and once in its setup, and the session must report exactly one failed test and one error. The output must contain the expected safe message for both, so that an unrelated error cannot pass. The complete printed output, including the short summary, contains none of the values.
4. **Logging and other printed output:** Everything logged at `WARNING` or above, including error details, and everything printed contains none of the values. `connection_checks.py` and `safe_test_database.py` have logged nothing. For these two modules, messages of every level are collected.

**A failing test must not reveal the values either:**

- A helper compares the output with the values. It compares complete names and numbers, not parts of them, so that `subtrack` is not found in `subtrack_test`. If it finds one, it reports only a label, such as "password found in the log", and never the value or the checked text.
- A wrapper around every test in this file replaces an unexpected error with its type and its line in the test file. It raises the new error only after the original one has been handled. During the test, it collects logs and printed output in memory, so that pytest cannot show them. The wrapper does not cover errors in fixtures. Fixtures in this file therefore put no values in their errors.
- The names of the tests contain no values.
- `test_failed_check_shows_only_labels` runs two dummy tests with `pytester`. Both fail on purpose with invented values in the message, an earlier error, an argument, a log and printed output:
  - Without the wrapper, the helper must find the values in the output. This proves that it notices them.
  - With the wrapper, the output must contain none of them.

### Test of a failed rebuild

A fake server cannot prove that PostgreSQL undoes a failed rebuild. The test `test_failed_rebuild_restores_the_database` in `tests/database/test_rebuild.py` therefore uses `subtrack_test`.

**Preparation in the test setup:** The function that empties and rebuilds the database receives the function for its last step, `upgrade head`, as a parameter with a default value. The normal setup always uses the default. The only `commit` follows after this step has returned. If an error occurs, the function rolls back and passes the error on. This is code for the tests, and the application is not changed.

1. Open a checked connection. Read the names and internal numbers (OIDs) of all tables, indexes and sequences in `public`, and the content of `alembic_version`. Confirm that the six tables exist, then close the connection.
2. Open a new checked connection, set a lock timeout of 5 seconds and call the real function with a replaced last step. This step:
   1. Reads the number of the current transaction with `pg_current_xact_id()`.
   2. Runs the real `upgrade head`.
   3. Reads the number again. It must be the same, which proves that the migration did not end the transaction.
   4. Confirms that the six tables exist with new OIDs, which proves that the rebuild has taken place.
   5. Raises an error. The function therefore never reaches its `commit`.
3. Confirm that the function passed on exactly this error, and that the connection is no longer in a transaction. This is checked before the connection is closed, so that closing it cannot be the reason for the rollback.
4. Close the connection and open a new checked one. Confirm that:
   - `pg_xact_status()` reports `aborted` for the transaction from step 2.
   - The names, the OIDs and the content of `alembic_version` are identical to step 1.

If anything had been committed before the error, the original tables would be gone, and their OIDs could not appear again. The test would then fail.

**Review by the human developer:** The test does not replace a review of the implementation. Before the test runs for the first time, Claude shows the rebuild function, `env.py` and the migration file, and the human developer confirms:

- Alembic uses the supplied connection and its open transaction, and does not start its own.
- No migration commits by itself, for example with `commit()`, the SQL command `COMMIT` or Alembic's `autocommit_block()`.
- The error is raised after the rebuild and before the only `commit`.
- The rollback is complete before the connection is closed.

No other connection to `subtrack_test` may be open during step 2. The automatic check for empty tables from Group 6 closes its connection before this test starts.

The test is written in this group, but runs for the first time in Group 7, before checkpoint 1. This first run is part B of "Test database" in V6.

**Database tests in Group 6:** The tests of Group 6 may use and rebuild `subtrack_test` as soon as part A has passed in Group 5 and the database is confirmed to be running. They do not wait for the review above or for part B, and they do not include `test_rebuild.py`.

**Required before the other database tests in Group 7:** Step 5 of Group 7 also runs `test_apply_migrations.py` and `test_seed.py`, which use `subtrack_test`, and the complete test suite, which includes the test of the failed rebuild. Before any of them runs, the following must be complete, in this order:

1. Part A of "Test database" in V6 has passed.
2. The human developer has reviewed the actual rebuild function, `env.py` and the migration code, as described above.
3. Part B of "Test database" in V6 has passed.

This adds no new test to Group 7. Until the review is complete and the test has passed, the rollback of a failed rebuild is not verified.

Only one test run can use `subtrack_test` at a time.

**Files created:** `backend/app/connection_checks.py`, `backend/tests/safe_test_database.py`, `backend/tests/test_connection_checks.py`, `backend/tests/database/conftest.py`, `backend/tests/database/test_rebuild.py`

**Files modified:** `backend/tests/fake_postgres.py`, `backend/tests/conftest.py` (activates `pytester`)

**Checks, in this order:**

1. Review of the port protection. Before part A runs for the first time, the human developer reviews with Claude the order of the steps in `test_only_the_fake_server_port_can_be_reached` and `test_protection_stays_active_in_nested_session`. Neither test may run before this review.
2. Part A of "Test database" in V6. It must pass with the development database stopped. It also repeats the 33 tests from Phase 1 (R37), because this group changes `conftest.py` and `fake_postgres.py`.
3. V3, only the part for Group 5. It is performed only after part A has passed and the database is confirmed to be running again.

Part B follows in Group 7.

## Group 6 – Schema tests ✅

**Result:** Tests prove that the schema matches the approved requirements and that PostgreSQL enforces the rules.

**Depends on:** the models (Group 3), the approved migration file (Group 4), the protected test database (Group 5) and a running PostgreSQL. All tests in this group need PostgreSQL and use only `subtrack_test`, through the checked connections from Group 5.

### Rules for all tests

1. **Empty tables:** Before each test, an automatic check counts the rows in all six tables. If a table is not empty, the test does not run, and the message names the table (R35).
2. **Undoing changes:** Each test runs in one transaction that is rolled back at the end. SQLAlchemy sessions join it with `join_transaction_mode="create_savepoint"`, so that even a `commit` inside a session is undone.
3. **Expected errors:** Each expected rejection runs inside a savepoint, a marker in a transaction to which it can return. Without it, PostgreSQL would refuse every further command in the test. After the rejection, the test returns to the savepoint and confirms that the connection still works.
4. **One change at a time:** An invalid value is tested in one of two ways. Otherwise, a different rule could cause the rejection:
   - **`UPDATE`:** The test first saves valid data and then changes only the tested value.
   - **`INSERT`:** The new row differs from otherwise valid data only in the tested value. This is necessary for a missing value and for a duplicate. For a duplicate, the first row is saved before, and only the unique combination is repeated.
5. **The right error:** Each test checks why PostgreSQL rejected the value:

   | Rejected because of | Checked in the error |
   |---|---|
   | `CHECK`, unique rule or foreign key | Type of error and name of the constraint or index |
   | A required column without a value, except `id` | Type of error and name of the column |
   | An `id` supplied in an `INSERT`, including `NULL` | Type of error (`428C9`, "generated always"), because PostgreSQL rejects it before the other rules are checked |
   | An existing `id` changed by an `UPDATE` | Type of error (`428C9`, "generated always"), for the same reason |
   | An infinite price in the normal `NUMERIC(10,2)` column | Numeric overflow, because the column type rejects it before the constraint is checked |
   | An infinite price while the column is temporarily `NUMERIC` without a size limit (step 12) | Type of error and the name `ck_subscriptions_price_finite_non_negative` |

6. **Reading again:** Whenever a test verifies what is stored, it queries PostgreSQL again. This applies after SQLAlchemy saves, assigns or edits data, after a deletion and after a change made by PostgreSQL. Python objects that are already loaded can contain old values, or values that were never saved. The test therefore first sends all changes with `flush` or `commit`. Then it reads the values with plain SQL, or empties the session with `expunge_all()` and loads the objects again. A `commit` is allowed only on a session that uses `join_transaction_mode="create_savepoint"` (rule 2), so that it ends only a savepoint. A test must never commit the outer transaction, which is still rolled back at the end of each test.
7. **One connection:** Only one connection to `subtrack_test` is open at a time, and the setup connection is closed before the first test. Removing or changing a table waits for other transactions that use it. Migration tests and the infinity test in step 12 also set a lock timeout of 5 seconds, so that a blocked test fails instead of waiting forever.
8. **No fixed IDs:** Tests never expect a particular `id`, because PostgreSQL does not reuse numbers after a rollback.

### Isolation – `test_isolation.py`

1. The check for empty tables accepts empty tables and detects a row that was left behind.
2. A row saved with `commit` in a session disappears when the test's transaction is rolled back.

### Migrations and schema – `test_migrations.py`

These tests insert or modify no rows in the six application tables. Alembic may modify its own table `alembic_version` during a downgrade or upgrade. PostgreSQL can undo changes to tables, so these tests also run in a transaction that is rolled back, which restores `alembic_version` too.

3. **Downgrade and rebuild (R24):** After the downgrade, none of the six tables exists. After another upgrade, the schema is the same as before.
4. **Schema matches the requirements:** The database is compared with an expected description in `expected_schema.py`. It is written by hand from R1 to R21 and D19, and never generated from the models, the migration or the database. For each of the six tables, it lists:
   - Columns with their type, whether they are required, their default value and, for `id`, the numbering with `GENERATED ALWAYS AS IDENTITY`.
   - Primary keys, foreign keys with their columns and deletion behavior, and unique rules.
   - Names of all `CHECK` constraints. PostgreSQL rewrites their conditions, so the tests in `test_rules.py` prove what they do.
   - Indexes, including the expression index (R12) and those in R21.

   Missing and additional entries both cause the test to fail. Other tables are ignored, because later phases may add them.
5. **Models match the database (R25):** Alembic's comparison finds no differences. Alembic does not compare the conditions of `CHECK` constraints, so the two tests M5a and M5b below compare PostgreSQL's own descriptions.

Step 4 is needed in addition to step 5, because the migration is generated from the models. A mistake in the models would appear in both, and step 5 would not notice it.

#### M5a – Comparing the migration with the models

The test uses one checked connection, one transaction and the same `public` schema twice in a row. The two versions never exist at the same time.

1. Open the checked connection, begin the transaction, confirm that the tables are empty and set the lock timeout.
2. The test setup has already built the schema with the migration. Read PostgreSQL's description of it and keep it in Python as A.
3. Run Alembic's downgrade through the same connection and confirm that all six tables are gone.
4. Build the schema from the models with `Base.metadata.create_all(connection, checkfirst=False)`. With `checkfirst=False`, a leftover table causes an error. Otherwise, SQLAlchemy would silently skip it, and the test could pass by mistake.
5. Read PostgreSQL's description again and keep it as B.
6. Confirm that A and B each contain all six tables and their `CHECK` constraints. Then compare them. They must be identical, and the test lists every difference.
7. Roll back the transaction, also if the test fails. This restores the original schema.

The descriptions come from PostgreSQL's system tables, not from Python metadata. Entries are matched by name:

| Part | Source in PostgreSQL |
|---|---|
| Columns: type, required, default, numbering | `pg_attribute`, `format_type()`, `pg_get_expr()` |
| Keys, unique rules and `CHECK` conditions | `pg_constraint`, `pg_get_constraintdef()` |
| Indexes, including `lower(name)` | `pg_get_indexdef()` |

The comparison is exact. If the same condition is written differently in the migration and the models, the test reports a difference, and both must be written the same way. Changing the migration for this reason also needs approval, as described below.

#### M5b – Proving that the comparison detects a changed condition

A comparison that finds nothing could also be broken. This separate test uses the same functions as M5a, on the schema built by the migration:

1. Read PostgreSQL's description and keep it as A.
2. Create a savepoint.
3. Drop the constraint `ck_subscriptions_price_finite_non_negative`.
4. Create it again with the same name but a different condition, `price >= 0`.
5. Read the description again. The comparison must report exactly this constraint.
6. Roll back to the savepoint.
7. Read the description once more. It must be identical to A, which proves that the original constraint and schema are restored.
8. Roll back the transaction.

#### Why these tests are safe

- The connection has passed all checks from Group 5 and belongs only to `subtrack_test`.
- SQLAlchemy and Alembic both use the open transaction and do not commit it. If the test program crashes, PostgreSQL rolls back by itself.
- Tests run one after another with one open connection, so the next test finds the original schema.

### Relationships, ownership and deletion – `test_relationships.py`

6. **Valid data:** Each kind of row can be saved and loaded, with exact prices.
7. **Relationships (R7):** Every one-to-many relationship works from both sides, and the many-to-many relationship works in both directions.
8. **Ownership in PostgreSQL (R9, R10, R14):** These changes are rejected:
   - Creating a subscription with another user's category.
   - Changing an existing subscription to another user's category.
   - Connecting a subscription to another user's reminder rule, with either user's ID in the connection.
   - Moving a category or reminder rule that is in use to another user.
   - Moving a subscription to another user while it has a category, and separately while it has a reminder rule.
9. **Ownership in Python (R16):** Assigning a category through the relationship, either the user's own or another user's, changes neither `user_id` nor `category_id` in the database.
10. **Deletion (R8, R13, R15),** each through SQL and through the models:

    | Deleted | Removed with it | Must remain |
    |---|---|---|
    | Category | Nothing | Its subscriptions, with the same `user_id` and an empty `category_id` |
    | Subscription | Its connections and notifications | The category and the reminder rules |
    | Reminder rule | Its connections | The subscriptions and their notifications |
    | User | All of that user's data | All data of another user |

    Each test creates all of these rows itself and follows the same order:

    1. Create the row to delete, all rows that depend on it, and unrelated rows that must survive. V4 lists them for each test.
    2. Before the deletion, query PostgreSQL and confirm that all of these rows exist. Otherwise, "nothing remains" could be true only because nothing was there.
    3. Remember all values of the rows that must survive.
    4. Delete the row and query PostgreSQL again.
    5. Confirm that the expected rows are gone, and that every surviving row still has the same values. The only allowed difference is the empty `category_id` after deleting a category.
11. **`updated_at` (D16),** for `users` and `subscriptions`: The test saves a row in which both `created_at` and `updated_at` have known values in the past, edits it through SQLAlchemy and reads it again from PostgreSQL. `updated_at` must be newer than its past value, and `created_at` must still have exactly its past value. Both past values are necessary because PostgreSQL's `now()` returns the same time throughout a transaction. Without them, the test could not see that `updated_at` changed, or that `created_at` was wrongly set again.

### Data rules – `test_rules.py`

These tests use plain SQL, so that only PostgreSQL can accept, reject or fill in a value.

12. **`CHECK` rules (R17, R18):** Each rule accepts valid values, including its limits, and rejects invalid ones. M3 compares only the names of these rules, and M5a compares only the migration with the models. These tests are therefore the only proof that the conditions themselves are correct, and V5 lists the values to test:
    - Every allowed billing cycle and every allowed status, for subscriptions and for notifications.
    - Every combination of a subscription's `status` with and without a `next_renewal_date`.
    - Every combination of a notification's `status` with and without a `sent_at`.
    - Concrete valid and invalid emails and currencies.
    - An infinite price, also while the column is temporarily `NUMERIC` without a size limit. Normally the column type rejects infinity first, so a missing condition in the constraint would not be noticed. The column is changed inside a savepoint, and returning to it restores `NUMERIC(10,2)`.
13. **Required columns:** Each required column except `id` rejects `NULL`. Without a default value, it also rejects a missing value. Required text columns reject empty text through their `CHECK` rule. `users.password_hash`, `categories.name` and `subscriptions.service_name` also reject text that consists only of spaces, tabs, newlines or a mixture of them. Text with whitespace between other characters is accepted. The four optional columns accept `NULL` where the rules allow it: `category_id`, `next_renewal_date`, `notes` and `sent_at`.
14. **Default values:** PostgreSQL itself fills in `reminders_enabled`, both `status` columns, `created_at` and `updated_at`.
15. **Unique rules (R19):** Each rule rejects duplicates, including `Streaming` and `streaming` for the same user. Different users may use the same category name and the same number of days.
16. **Automatic IDs (D19):** In each of the five tables with an `id`, PostgreSQL chooses the `id` when it is left out. It rejects an `id` supplied by the test, both a number and an explicit `NULL`. In each of the same five tables, the test also tries to update the `id` of a valid existing row to a different explicit value inside a savepoint. PostgreSQL must reject this with the error `428C9`. After returning to the savepoint, the test confirms that the transaction is still usable, reads the row again and confirms that its original `id` is unchanged.

### If a test finds an error in the migration

The approval in Group 4 applies only to the migration file as it was reviewed. If the file needs a correction:

1. Stop and show the human developer the failed test and its cause.
2. Show the proposed change to the migration, and to the models if they are also wrong.
3. Change the files only after explicit approval of the corrected version.
4. Run all tests of this group again.

A test is not weakened to make it pass. If `expected_schema.py` itself is wrong, it is corrected only by comparing it with the requirements, and the change is shown to the human developer.

**Files created:** `backend/tests/database/expected_schema.py`, `backend/tests/database/helpers.py` (valid sample rows and the check for expected errors), `backend/tests/database/test_isolation.py`, `backend/tests/database/test_migrations.py`, `backend/tests/database/test_relationships.py`, `backend/tests/database/test_rules.py`

**Files modified:** `backend/tests/database/conftest.py` (the check for empty tables)

**Checks:** V3 (only the part for Group 6), V4, V5

## Group 7 – Migration of the development database and seed data ✅

**Result:** The approved migration is applied to the development database, and one safe command adds sample data.

**Depends on:** Alembic (Group 2), the models (Group 3), the approved migration file (Group 4), the connection checks, the extended fake server and `subtrack_test` (Group 5), and passing schema tests (Group 6).

### Steps

1. Write the function that adds the sample data below, in `seed.py`. It receives an open connection and the sample data as input. The approved sample data is a read-only constant in `seed.py`. The command always uses this constant and has no option for other data. Only tests may supply a changed copy. The function only inserts missing rows, and it never updates, deletes, commits or rolls back. The order is users, categories, reminder rules, subscriptions, connections and notifications.
2. Write the command `python -m app.seed` with the six steps from section 4.1 of the requirements. Only the command commits, once, after all rows have been added and the check directly before the commit has passed, as described in "Commit and failures of both commands". Only after PostgreSQL has confirmed the commit, it reports success and prints how many rows it added to each table.
3. Write the command `python -m app.migrate_development`, as described below.
4. Extend the fake server from Group 5 so that it also accepts `COMMIT`, or closes the connection after receiving it without an answer. Add a method that immediately disconnects all open connections, while the server keeps listening. The existing method `stop()` stays unchanged. It is not sufficient here, because Python keeps a socket open while another part of the server is still reading from it. For all other commands, the default behavior stays the same.
5. Write the tests described below. Then perform the following in exactly this order. If anything fails, stop:
   1. **Part A** of "Test database" in V6. It runs all tests that need no PostgreSQL, including `test_seed_target.py` and `test_migrate_development.py`. Before its first run in this group, the human developer reviews the order of the steps in both versions of `test_only_the_own_port_can_be_reached` with Claude.
   2. **Review:** The human developer reviews the actual rebuild function, `env.py` and the migration code with Claude, as described in Group 5.
   3. **Part B** of "Test database" in V6. It runs only `test_rebuild.py`, which was written in Group 5 and is not one of the tests described below.
   4. **Remaining Group 7 tests:** First `test_apply_migrations.py`, then `test_seed.py`. Both use `subtrack_test`.
   5. **Complete test suite**, as described in V6 under "Complete test suite before checkpoint 1". The block in V8 cannot be used yet, because it counts rows in tables that the development database does not have before checkpoint 1.
   6. **Refusing a wrong target**, as described in V6. It runs both real commands with a wrong database name and needs its own approval. It must pass before checkpoint 1.

   In this group, no test that uses or rebuilds `subtrack_test` may run before part A has passed and the review is complete. `test_rebuild.py` is the first of them. `test_apply_migrations.py`, `test_seed.py` and the complete test suite follow only after part B has passed.
6. **Checkpoint 1 – migration:** Stop and ask for approval. Only then apply the migration to the development database and verify it with V3.
7. **Checkpoint 2 – seed data:** Stop and ask for a separate approval. Only then run the seed command twice on the development database and verify it with V7.

The approval of this plan is not an approval of either checkpoint, and the approval of checkpoint 1 does not include checkpoint 2.

### Sample data

All names are invented, and the data contains no real person or service. `example.com` is reserved for examples, so no email can reach anyone. "Today" is the date in UTC of PostgreSQL's `now()`, which the function reads once. PostgreSQL uses the same `now()` for `created_at` in this transaction, so both always match. This applies only to the sample data and does not answer Q11.

**Dates in UTC:** PostgreSQL stores a `TIMESTAMPTZ` as an exact point in time, but converts it to a date with the time zone of the session. A plain `now()::date` could therefore give a different day on another computer. The function never relies on this setting. It uses these explicit conversions:

| Value | Calculation in PostgreSQL |
|---|---|
| Today | `(now() AT TIME ZONE 'UTC')::date` |
| Day on which a sample subscription was created | `(created_at AT TIME ZONE 'UTC')::date` |
| `sent_at`, midnight UTC on the day of the reminder | `(renewal_date - days_before)::timestamp AT TIME ZONE 'UTC'` |

In the first two rows, `AT TIME ZONE 'UTC'` gives the date and time in UTC, from which the date is taken. In the last row, it works in the other direction: the date at 00:00 is understood as UTC and becomes an exact point in time.

**Users**

| Key | Email | `password_hash` | `reminders_enabled` |
|---|---|---|---|
| Ana | `seed.ana@example.com` | `!seed-user-cannot-log-in` | `true` |
| Ben | `seed.ben@example.com` | `!seed-user-cannot-log-in` | `true` |

The value of `password_hash` is a marker and not a valid hash, so nobody can log in with it (R33).

**Categories and reminder rules**

| Owner | Categories | Reminder rules (days before) |
|---|---|---|
| Ana | `Streaming`, `Productivity` | 7, 1 |
| Ben | `Streaming`, `Fitness` | 3 |

**Subscriptions and their connected rules**

| Owner | Service name | Price | Billing cycle | Status | Next renewal | Category | Rules | Marker in `notes` |
|---|---|---|---|---|---|---|---|---|
| Ana | `Example Video` | 9.99 EUR | `monthly` | `active` | Today + 7 days | `Streaming` | 7, 1 | `[seed:ana-video]` |
| Ana | `Example Music` | 59.99 EUR | `yearly` | `active` | Today + 30 days | `Streaming` | 7 | `[seed:ana-music]` |
| Ana | `Example News` | 2.50 EUR | `weekly` | `active` | Today + 3 days | None | 1 | `[seed:ana-news]` |
| Ana | `Example Notes` | 12.00 USD | `quarterly` | `paused` | `NULL` | `Productivity` | None | `[seed:ana-notes]` |
| Ben | `Example Video` | 19.90 BAM | `monthly` | `active` | Today + 14 days | `Streaming` | 3 | `[seed:ben-video]` |
| Ben | `Example Gym` | 25.00 BAM | `monthly` | `cancelled` | `NULL` | `Fitness` | None | `[seed:ben-gym]` |

The complete text in `notes` is `Sample data. Keep this marker:` followed by a space and the marker.

**Reminder notifications**

| Subscription | Days before | `renewal_date` | `status` | `sent_at` |
|---|---|---|---|---|
| Ana, `Example Video` | 7 | Today + 7 days, the next renewal | `sent` | Today at 00:00 UTC, which is the day of the reminder |
| Ana, `Example Video` | 1 | Today + 7 days, the next renewal | `pending` | `NULL` |
| Ana, `Example News` | 1 | Today - 4 days, the previous renewal | `failed` | `NULL` |
| Ben, `Example Video` | 3 | Today + 14 days, the next renewal | `pending` | `NULL` |

For notifications, "today" means the day on which their sample subscription was created, as explained below. In the first run, this is the current day.

**Number of rows in an empty database**

| `users` | `categories` | `subscriptions` | `reminder_rules` | `subscription_reminder_rules` | `reminder_notifications` |
|---|---|---|---|---|---|
| 2 | 4 | 6 | 3 | 5 | 4 |

### Recognizing existing rows

Repeating the command adds only missing rows (D17), also on a later day. Existing rows are recognized as follows:

| Table | Recognized by |
|---|---|
| `users` | Email, and `password_hash` must still be exactly the marker |
| `categories` | Sample user and lowercase name, which are unique in the database (R12) |
| `subscriptions` | Sample user and the marker in `notes` |
| `reminder_rules` | Sample user and days before renewal, which are unique in the database (R19) |
| `subscription_reminder_rules` | Sample subscription and rule |
| `reminder_notifications` | Sample subscription, days before renewal and original renewal date, which are unique together in the database (R19) |

**Why subscriptions need a marker:** R3 allows the same service name more than once, so owner and name do not identify a sample subscription. An `id` does not either, because PostgreSQL chooses it (D19). The existing optional column `notes` can hold a marker without changing the schema. The search accepts additional text before and after the marker, so a developer can still add notes. It looks for the exact marker and does not treat any character as a placeholder.

A subscription without the marker is never treated as sample data, whatever its name or `id`. Connections and notifications are added only to subscriptions that were found by their marker or created in the same run.

**Why notifications need the original renewal date:** A subscription can have several notifications with the same days before renewal, one for each renewal date. If only the subscription and the days were compared, a notification for another renewal could be mistaken for the sample, and the sample would be missing.

The function calculates the original renewal date from the day on which the sample subscription was created, `(created_at AT TIME ZONE 'UTC')::date`, and the number of days in the sample data. It does not use the current day or the stored `next_renewal_date`, because both can change. The calculated date therefore stays the same in every run. The function then looks for a notification with exactly this subscription, renewal date and days before:

- If it exists, it stays unchanged, whatever its status is. The database allows only one such notification, so there is never a choice between several.
- If it does not exist, it is added. Notifications with other renewal dates are ignored and stay unchanged.

**Limitation:** An existing notification with the same subscription, renewal date and days before is always treated as the sample and left unchanged, even if a developer or a later feature created it. The function cannot tell the difference, because the table has no column for a marker. It could not add a second one either, because the unique rule (R19) forbids it. In this case, the values of the sample, such as its status, may be missing from the data.

### Special cases when the command is repeated

| Case | Behavior |
|---|---|
| A sample row was changed, but is still recognized | It stays unchanged |
| A user-created subscription has the same owner and service name | It is ignored and stays unchanged. The sample subscription is added separately if its marker is missing |
| The marker was removed from a sample subscription | That row now belongs to the developer and stays unchanged. The original is added again |
| Two subscriptions of the same user contain the same marker, for example after copying | The command stops, because it cannot tell which one is the sample. Everything is undone |
| The email exists, but `password_hash` is not exactly the marker | The command stops, because this may be a real account. Everything is undone |
| The email of a sample user was changed | The original user is added again with all sample data |
| A category was deleted or renamed | The original is added again. Existing subscriptions are not connected to it |
| A reminder rule was changed or deleted | The original is added again and connected to the sample subscriptions |
| A connection was deleted | It is added again |
| The `next_renewal_date` of a sample subscription was changed or emptied | The subscription and its notifications stay unchanged. No notification is added for the new date |
| A sample subscription has another notification with the same days before, but a different renewal date | It is ignored and stays unchanged. The sample notification is added separately if it is missing |
| A notification with the same subscription, renewal date and days before exists, but was not created by the seed command | It is treated as the sample and stays unchanged. No second one is added |
| The status of a sample notification was changed | It stays unchanged |
| A sample notification was deleted, or its renewal date or days before were changed | The original is added again with its original renewal date. A changed row stays unchanged |

**Never run the seed command twice at the same time.** The database has no unique rule for the markers. Two simultaneous runs could therefore both add a missing sample subscription. Later runs would then stop, because the marker exists twice.

For the notification with the status `sent`, `sent_at` is 00:00 UTC on the day of the reminder, which is its renewal date minus the days before, with the explicit conversion shown above. This is always the day on which the subscription was created, so it never lies in the future.

When the command stops, the exit code is `1`. The message describes the problem without showing an email or another stored value.

### Safe migration command

The command `alembic upgrade head` follows the settings and does not check its target. Looking at the settings beforehand is not enough, because a variable such as `PGHOSTADDR` can redirect the connection. The development database is therefore migrated with `python -m app.migrate_development`:

1. Open a connection with the same function as the seed command. It performs steps 1 to 5 from section 4.1: the settings, the configured target including the refusal of every `PG*` variable, one connection to `127.0.0.1`, the database name reported by PostgreSQL and the actual address (`hostaddr`).
2. Pass this open connection to Alembic, which runs `upgrade head`. `env.py` already supports this from Group 2. It then uses only this connection and does not load the settings.
3. Run Alembic's `check` through the same connection. It confirms that the models and the database match. If it succeeds, Alembic prints its own success message at this point, before the commit. `apply_migrations` therefore creates Alembic's `Config` object with a text buffer in memory as its `stdout`. The message goes into this buffer and is never shown, because the changes are not saved yet. The command reports the result itself in step 4. Python's normal output is not redirected.

   Failures stay visible, because Alembic reports them as exceptions and not through this output. `apply_migrations` passes every exception on unchanged. Through an optional second argument, it tells the command whether the upgrade or `check` is running. The message names this step and the type of the error, such as `Failed during Alembic's check (AutogenerateDiffsDetected). Everything was undone.` It does not show Alembic's original message, which lists the differences.
4. Check the transaction and commit once, as described below. Only after PostgreSQL has confirmed the commit, report that all checks passed, that the upgrade succeeded and that `check` found no new operations.

Steps 2 and 3 are in one function, `apply_migrations(connection)` in `migrate_development.py`. It receives the open connection, and it never commits, rolls back or opens a connection. Before it calls Alembic, it refuses unless both of these are true:

- `connection.in_transaction()` is true. Alembic checks the same value. If it were false, Alembic would commit the upgrade itself, before `check` has run.
- Psycopg reports the transaction status `INTRANS`. In autocommit mode, SQLAlchemy can report a transaction although PostgreSQL saves every command immediately.

The first query of the connection checks starts this transaction. The command does not end it before step 4.

**Commit and failures of both commands:** One function in `seed.py` checks the transaction and commits. Both commands use it, so the rules are defined only once. It works in this order:

1. Read the state of the transaction. The commit is allowed only if `connection.in_transaction()` is true and Psycopg reports `INTRANS`. No other database command runs between this check and the commit.
2. Remember that the commit has started.
3. Commit once.
4. Directly after the commit has returned without an error, remember that it is confirmed.

Only then does the command close the connection and report success.

If the check in item 1 fails, `COMMIT` is not sent. This table applies only to this check, before the commit has started:

| State | Meaning | Result |
|---|---|---|
| `INERROR` | A command in the transaction has failed | Everything is undone |
| `UNKNOWN` | The connection was lost before the commit started | Everything is undone, because the command has not sent `COMMIT` |
| `IDLE`, any other state, or no transaction in SQLAlchemy | The transaction has ended unexpectedly, or its state is not clear | Uncertain |

Every failure ends with exit code `1`, except for `Ctrl+C` while Python is still loading the command or is already ending it, as described in section 4.1 of the requirements. The command also catches unexpected errors and `KeyboardInterrupt`, which Python raises for `Ctrl+C`. It shows only the type of an error, so that no connection details appear. The message depends on what the command has remembered:

- **The commit has not started:** Everything is undone, also if the connection is lost. PostgreSQL saves nothing without a commit. The only exception is the uncertain result in the table above.
- **The commit has started, but is not confirmed:** The result is always uncertain, for every type of error and for `Ctrl+C`. PostgreSQL has saved either everything or nothing. The command says this, does not claim that everything was undone, and does not log in again. The state that Psycopg reports now, such as `UNKNOWN`, and a rollback that ends without an error never change this result.
- **The commit is confirmed:** The changes are saved. If a later step fails, the command says that the changes were saved but that it did not finish normally. If the normal output does not work, it tries to write this message to the error output.

Only this function sends `COMMIT`. It stores both facts, "started" and "confirmed", where the failure handling of the command can still read them after an error or `Ctrl+C`.

**Safe output:** A message contains only fixed texts written in our own code and the type of an error. The original message and the traceback of a caught error are never printed.

Libraries can also write to the terminal by themselves, and their texts can contain the host, the username or a complete error message. Both commands therefore use one function in `seed.py` that protects these sources from before the settings are loaded until the connection is completely closed:

- **Loggers `psycopg`, `sqlalchemy`, `alembic` and `pydantic_settings`:** Their handlers are replaced by a collector, and their `propagate` setting is temporarily `False`, so they pass nothing on to the root logger. For every existing logger below them, at every level, the handlers are temporarily removed and `propagate` is temporarily set to `True`, also if it was `False` before. Their messages therefore always reach the collector, and no other handler receives an original message. The root logger and all other loggers stay unchanged.
- **Python warnings:** The function `warnings.showwarning` is replaced. The warning filters stay the same.
- **Errors that Python reports by itself while it removes objects from memory:** The function `sys.unraisablehook` is replaced.

The collector handles messages with the level `WARNING` or higher. It keeps only the name of the library or source, the severity and the type of the error or warning. If a log message contains no error, the type is left out. It never builds the original text, and it keeps no reference to the message, its arguments, the error or the traceback. The command shows each entry as a short note, such as `Note: sqlalchemy reported an error (OperationalError).` Logging is not switched off, and its levels stay the same.

**Effect on the result:**

| When the entry is collected | Effect |
|---|---|
| Before the commit has started | Information only. The command continues |
| After the commit has started, but before it is confirmed | Information only. The result depends on the commit |
| After the confirmed commit, until the connection is completely closed | Every entry leads to the message that the changes were saved but that the command did not finish normally, and to exit code `1` |

If a library cannot continue, it raises an exception. This is handled as a failure, independently of any entry. The last row is necessary because SQLAlchemy only logs some errors that occur while a connection is closed.

**If the collector itself fails:** The collector catches the error and remembers only that a message could not be processed. The command then shows the fixed text `Note: A library message could not be processed.` This counts like any other entry in the table above. The method `handleError` of Python's logging system is replaced, because it would print the original message and its arguments. The replaced functions for warnings and for errors in memory cleanup follow the same rule.

**Restoring the configuration:** Before the function changes anything, it remembers the original handlers and the original `propagate` value of each of the four loggers and of every existing logger below them, and both replaced functions. All changes are made inside `try`. The `finally` block gives every one of these loggers its own original handlers and its own original `propagate` value back, and restores both functions. A logger that had `propagate=False` before therefore has it again afterwards. This also applies after an error, after `Ctrl+C` and if the setup is only partly complete. The notes are printed only afterwards.

**Limitations:** Text that a compiled library writes directly to the terminal, without using Python, is not covered. Another `Ctrl+C` during the restoration can interrupt it. A handler that a library adds while the command is running would not be removed. The installed libraries do this only if SQLAlchemy's option `echo` is used, which this project does not use.

**Lost connection that was not noticed:** Psycopg can still report `INTRANS` although the connection is already lost, because it notices the loss only when it uses the connection. The commit then starts and fails. The result is uncertain, even if `COMMIT` never reached PostgreSQL.

**Why the target cannot change after the check:**

- A PostgreSQL connection belongs to one server and one database for its whole lifetime.
- The checks, the upgrade and the commit run in one transaction on this connection. If the connection is lost before the commit is sent, the transaction is lost too. If it is lost during the commit, the result is uncertain. In both cases, the command stops and never logs in again.
- Alembic receives the open connection, not an address, so it cannot connect to a different database.

The approved database name and hosts remain constants in `seed.py`, as D18 requires. The function that opens and checks the connection is also in `seed.py`. `migrate_development.py` uses the constants and this function from there, so they are defined only once. The checks use `connection_checks.py` from Group 5. The approach in "Verifying the connection address" applies unchanged to both commands. The test setup from Group 5 uses the same approach, but refuses only `PGHOSTADDR`.

**Production in Phase 9:** The normal command `alembic upgrade head` keeps working with the settings and contains no development constants. Phase 9 can therefore migrate a production database with another name and define its own checks.

### Tests of both commands without PostgreSQL

These tests are in `test_seed_target.py` and `test_migrate_development.py`. For the seed command, the table in "Verifying the connection address" applies. The migration command is tested with the same situations. The function that adds rows, or Alembic's `upgrade` and `check`, is replaced, so that each test can prove whether it was called and with which connection.

In addition, both commands are tested as follows:

- **Unreachable server:** The command refuses. A second fake server confirms that no other server was tried.
- **Order:** The rows or the migration follow only after all checks, on the same connection that was checked. `COMMIT` is sent exactly once, at the end.
- **Refusal or failure before the commit:** The server never receives `COMMIT`.
- **Connection lost during the commit:** The server receives `COMMIT` exactly once and closes the connection without an answer. The test confirms that Psycopg then reports `UNKNOWN`. The message still says that the result is uncertain, and the command does not connect again.
- **Connection lost without being noticed:** After the rows or the migration have been added, the server disconnects the open connection with the new method from step 4, but keeps listening. The test confirms that Psycopg still reports `INTRANS` directly before the commit. The server receives no `COMMIT` and no second connection, but the message says that the result is uncertain.
- **State after the commit has started:** The commit fails, once with a connection error and once with `KeyboardInterrupt`. For each of them, Psycopg afterwards reports `UNKNOWN`, `INERROR` and `IDLE`, one after another in separate tests, and a rollback ends without an error. In all six cases, the message says that the result is uncertain, and never that anything was undone or saved.
- **Rollback by the command itself:** Adding the rows, or the migration, fails. The server receives and confirms `ROLLBACK`, and never receives `COMMIT`. The message says that everything was undone.
- **Transaction directly before the commit:** The reported state is replaced only after the rows or the migration have been added. The real transaction stays open, so a missing check would send `COMMIT` and be noticed. In every case below, the server receives no `COMMIT`, and the command does not report success.
  - **Failed:** Psycopg's reported state is replaced with `INERROR`. The command rolls back, and the server confirms `ROLLBACK`. The message says that everything was undone.
  - **Lost:** The state reported to the check is replaced with `UNKNOWN`. The commit has not started, so the message says that everything was undone.
  - **Ended unexpectedly:** The reported state is replaced with `IDLE`. The result is uncertain, because the command cannot see whether a commit or a rollback ended the transaction.
  - **Unclear:** The reported state is replaced with `ACTIVE`. Separately, SQLAlchemy reports that no transaction is open. In both cases, the result is uncertain.
- **Error after the confirmed commit:** Closing the connection fails, and separately showing the report fails. The server has received `COMMIT` exactly once. The message says that the changes were saved.
- **Safe output:** These tests use invented values for the username, password, host, port, database name and error text. None of them may appear in the output:
  - **Raw error:** Adding the rows, or the migration, fails with an error that contains all values, also in its original cause. The output shows only the type of the error and no traceback.
  - **Real library messages:** Closing the Psycopg connection fails, so SQLAlchemy logs the error. Separately, cancelling a query fails, so Psycopg logs a warning. The output shows a note with the name of the library, the severity and the type of the error.
  - **All protected sources:** Each protected logger, a logger below it, a Python warning and an error while an object is removed receive the values, including a traceback.
  - **Existing handlers:** Before the command starts, the test adds its own handlers to the root logger, to a protected logger and to a logger below it. None of them receives a message from the protected loggers. A message from another logger still reaches the handler of the root logger.
  - **Logger with `propagate=False`:** Before the command starts, a logger below each of the four protected loggers has its own handler and `propagate=False`. While the command is running, it logs a message that contains the values. The test confirms that the collector receives exactly one entry for this message, that the original handler receives nothing, and that the output shows only the safe note. Afterwards, the logger has its original handler and `propagate=False` again.
  - **Control:** Without the protection, the same messages do contain the values. This proves that the test can notice them.
  - **Entry before the commit:** A library logs a warning, and separately an error, but nothing fails. The command commits, shows the note and ends with exit code `0`.
  - **Entry after the confirmed commit:** A library logs a warning, and separately an error, while the connection is closed. The message says that the changes were saved but that the command did not finish normally, and the exit code is `1`.
  - **Entry together with a failure:** A library logs an error, and the command fails before the commit, and separately during the commit. The message says undone or uncertain, in this order.
  - **Failure of the collector:** Processing a message fails with an error that contains the values, once before the commit and once after it is confirmed. The output shows only the fixed note, and the exit codes are `0` and `1`, in this order.
  - **Restored configuration:** After a success, an error, `Ctrl+C` and a setup that is interrupted after only some loggers have been changed, the handlers, the levels, the warning filters and both replaced functions are the same as before. Each protected logger and each logger below it has its own original `propagate` value. The test uses loggers below the protected ones with `propagate=True` and with `propagate=False`.
- **`Ctrl+C`:** The tests raise `KeyboardInterrupt` at four fixed moments:
  - While the rows or the migration are being added: everything is undone, and no `COMMIT` was sent.
  - After the commit has started, but before `COMMIT` is sent: the result is uncertain. The test knows that nothing was sent, but the command cannot know this.
  - After the server has received `COMMIT`, but before the command has remembered the confirmation: the result is uncertain.
  - After the confirmation has been remembered: the changes were saved.
- **Migration command:** If Alembic's `check` finds a difference, everything is undone. The following is also tested:
  - **Early success message:** The replaced `check` prints a success message with `print_stdout` of the supplied `Config` object, as the real one does, and the commit then fails. This message does not appear in the output. Separately, if the commit succeeds, only the command's own report appears, after the server has confirmed `COMMIT`.
  - **Visible failures:** The upgrade fails, and separately `check` fails, each with an error that contains invented values. The message names the correct step and the type of the error, says that everything was undone and contains none of the values. The exit code is `1`.
- **Missing transaction:** `apply_migrations` refuses a connection without an open transaction, and separately one in autocommit mode. In both cases, neither `upgrade` nor `check` is called.

**Protection against the real port:** The settings for tests contain port 5432, which the development database also uses. Each of these two files therefore has its own fixture, as in Group 5, which runs automatically before every test in the file:

1. It starts a fake server. With pytest's `monkeypatch`, it sets `POSTGRES_PORT` to the free port of this server and removes every variable whose name starts with `PG`.
2. It makes every attempt to connect to a port that does not belong to the test fail before a connection is opened.

**Test of this protection:** Each of the two files contains `test_only_the_own_port_can_be_reached`. It runs the complete command and follows the approved method from Group 5. The order is part of the protection. If one step fails, the test stops:

1. Replace `psycopg.pq.PGconn` with the recorder from Group 5, and confirm that `psycopg.generators.pq.PGconn` is now this recorder. From here on, Psycopg cannot open a connection, even if the protection is broken.
2. Find the active protection without requesting the fixture by name. The test therefore fails if the protection no longer starts automatically.
3. Run the command with the port of the fake server. The recorder must be reached exactly once, and the protection must have blocked nothing.
4. Only then, set `POSTGRES_PORT` to 5432 and afterwards to 15432, and run the command with each. The protection must block exactly one attempt each time, and the recorder must receive no further call.
5. Confirm that every run ended with exit code `1`, that the function that adds rows or Alembic was never called, and that the fake server received no connection.

The recorder and the function that finds the protection are imported from `test_connection_checks.py`, which stays unchanged.

For the unreachable server, the test reserves a free port on which nothing answers. These tests also use only the invented credentials from Phase 1.

**Environment variables:** The fixtures and tests in these two files change environment variables only with `monkeypatch`, never directly through `os.environ`. After each test, pytest then automatically restores the original values, also if the test fails. No variable is permanently changed or removed.

### Tests of the migration function in `subtrack_test`

These tests are in `tests/database/test_apply_migrations.py`. They call the real `apply_migrations` with the real `upgrade` and `check`. They read OIDs, the content of `alembic_version` and the transaction number in the same way as `test_rebuild.py`, which stays unchanged.

Every connection comes from `open_connection` and leads only to `subtrack_test`. The test itself starts and ends the transaction. The downgrade, the upgrade and `check` all run inside it, and neither the test nor `apply_migrations` commits. Only the shared setup from Group 5 commits, when it rebuilds `subtrack_test` before the first test.

Both tests start as follows:

1. Open a checked connection and set a lock timeout of 5 seconds. This starts the transaction.
2. Remember the OIDs of all tables, indexes and sequences, the content of `alembic_version` and the description of the six tables.
3. Read the number of the transaction with `pg_current_xact_id()`.
4. Run Alembic's downgrade to `base`. Confirm that none of the six tables exists, that `alembic_version` is empty, as in the development database before checkpoint 1, and that the transaction number is unchanged.

**Success:**

1. Call `apply_migrations`. It must end without an error.
2. Confirm that the description of the six tables is the same as before, that they have new OIDs, that `alembic_version` contains exactly `0001`, that the transaction number is unchanged and that the status is still `INTRANS`.

**Failure after a successful upgrade:**

1. Create a table that the models do not contain.
2. Call `apply_migrations`. It must pass on Alembic's error `AutogenerateDiffsDetected`, and the only difference must be the additional table.
3. Confirm that the six tables exist with new OIDs and that the transaction number is unchanged. This proves that there was something to undo.

**Rollback, at the end of both tests:**

1. Roll back. While the connection is still open, confirm that it is no longer in a transaction, so that closing it cannot be the reason for the rollback.
2. Close it and open a new checked connection.
3. Confirm that `pg_xact_status()` reports `aborted` for the remembered transaction, that all OIDs and the content of `alembic_version` are the same as at the start, and that the additional table does not exist.

If anything had been committed, the original tables would be gone, and their OIDs could not appear again.

**Limitation:** The complete command accepts only `subtrack`, so its commit is tested only with a fake server. Checkpoint 1 is the first time that the complete command runs with PostgreSQL.

### Tests of the sample data in `subtrack_test`

These tests are in `test_seed.py`, call the function directly and follow the rules for all tests from Group 6.

1. **Sample data:** In empty tables, the function adds exactly the rows, values and numbers listed above, including every `sent_at`.
2. **Repeating:** The test changes sample rows and adds its own rows. It then remembers every value in all six tables and calls the function again, on the same day and on a later day. All values must be identical, and the function sent no `UPDATE` or `DELETE`. To simulate a later day, the test itself first moves all dates and times of the sample rows, including `created_at`, 10 days into the past.
3. **User-created subscription:** Before the first call, the test creates only the sample user Ana and a subscription named `Example Video` without a marker. It therefore has a lower `id` than the sample. Afterwards, it is unchanged and has no connections or notifications. The sample subscription exists separately.
4. **Special cases:** Every case in the table above behaves as described. For notifications, the test also adds one with the same days before but another renewal date, changes the `next_renewal_date` of the subscription and calls the function again. The added notification stays unchanged, and no further notification appears. The test then deletes the sample notification and calls the function once more. The sample returns with its original renewal date.
5. **Failure with existing data:**
   1. **Prepare the input:** In Python, make a copy of the sample data in which only the last notification (Ben, `Example Video`) differs: its `days_before` is 61 instead of 3. The constant in `seed.py` stays unchanged. The invalid notification exists only in this copy and is never inserted beforehand.
   2. **Prepare the database:** Save valid rows in all six tables that do not belong to the sample data. Read and remember every value in all six tables.
   3. Create a savepoint and start recording the `INSERT` commands that PostgreSQL has completed successfully, with the number of rows for each table.
   4. **Call the function with the copy.** It does not check the value itself, so it sends the last notification to PostgreSQL like every other row.
   5. **Confirm the rejection:** PostgreSQL rejects the last notification. The error names the `CHECK` constraint for `days_before` in `reminder_notifications`. The function passes the error on.
   6. **Confirm that work had been done:** The recording shows exactly 2 users, 4 categories, 3 reminder rules, 6 subscriptions, 5 connections and the first 3 notifications. The recording is necessary because PostgreSQL accepts no queries after an error until the rollback. Without this step, the test would not prove that anything was undone.
   7. **Confirm the rollback:** Roll back to the savepoint, read all six tables again and compare them with step 2. They must contain exactly the original rows and values.
6. **Failure with a complete rollback:** The test calls the function with the same invalid copy, but starts with empty tables. After the rejection, it rolls back the whole transaction, as the command does, and confirms in a new transaction that all six tables are empty.
7. **Time zone of the session:** Both parts run with the session time zones `UTC`, `Pacific/Kiritimati` (14 hours ahead of UTC) and `Etc/GMT+12` (12 hours behind UTC). At every moment, at least one of the last two has a different date than UTC, so a missing conversion is always noticed. All runs happen one after another in the same transaction, so `now()` is the same in each of them.
   1. **Today:** Every run starts with the same state, in which all six tables are empty. For each of the three time zones, the test does the following:
      1. Confirm that all six tables are empty.
      2. Create a savepoint for this run.
      3. Set the time zone with `SET LOCAL TIME ZONE` and call the function.
      4. Set the session to UTC, read all rows of the six tables from PostgreSQL and record them in Python. Verify the number of rows and the values against the sample data. "Today" must be the UTC date of `now()`.
      5. Roll back to the savepoint of this run. This removes the added rows and restores the time zone.
      6. Confirm that all six tables are empty again before the next run starts.

      After the third run, the test compares the three recorded results with each other. All rows and values must be identical, except for the `id` values, because PostgreSQL does not reuse numbers after a rollback. Rows that refer to an `id` are therefore compared by what they refer to, such as the user's email or the marker of the subscription.
   2. **Existing subscription:** The test uses two fixed creation times, 2026-03-01 00:30 UTC and 2026-03-01 23:30 UTC. For each of the six combinations of time zone and creation time, it does the following:
      1. Confirm that all six tables are empty, and create a savepoint for this combination.
      2. Save these rows before calling the function, so that the function must recognize them:
         - The sample user Ana, with the email `seed.ana@example.com` and exactly the marker `!seed-user-cannot-log-in` as `password_hash`.
         - Her category `Streaming`.
         - Her subscription `Example Video`. Except for the three date fields below, it has exactly the values from the sample data, including the category and the complete text in `notes` with the marker `[seed:ana-video]`.

         Three date fields of the subscription are set intentionally for this test and are not calculated from the current date: `created_at` and `updated_at` are the fixed creation time, and `next_renewal_date` is 2026-03-08. This represents a subscription that the seed command added on 2026-03-01, because the sample data places the renewal 7 days after that day.
      3. Remember the `id` and all other values of these three rows.
      4. Set the time zone with `SET LOCAL TIME ZONE` and call the function.
      5. Set the session to UTC, read all rows from PostgreSQL and record them in Python. Then verify:
         - The function recognized the subscription. Exactly one subscription of Ana contains the marker `[seed:ana-video]`, and it has the remembered `id`. The numbers of rows in all six tables match the sample data, so there is no duplicate.
         - All values of the three existing rows are unchanged, including `created_at`.
         - The function added both notifications to this subscription. Both have the `renewal_date` 2026-03-08. For the status `sent`, `sent_at` is exactly 2026-03-01 00:00 UTC. For the status `pending`, it is `NULL`. These expected values are written by hand and not calculated with the same SQL.
      6. Set the session with `SET LOCAL TIME ZONE` to a different one of the three time zones than in step 4: `Pacific/Kiritimati` after `UTC`, `Etc/GMT+12` after `Pacific/Kiritimati`, and `UTC` after `Etc/GMT+12`. Call the function again. Then set the session to UTC, read all rows again and compare them with the rows recorded in step 5. The second call must have added nothing and changed nothing.
      7. Roll back to the savepoint of this combination, and confirm that all six tables are empty again before the next one starts.

      An `id` is compared only with the one remembered in the same combination. Between combinations, rows are compared by what they refer to, as in part 1.

   Before comparing, the test sets the session to UTC, because PostgreSQL shows the same point in time differently in each time zone.

For the recording in test 5, the function inserts the notifications one after another and not in one command. Test 5 needs a savepoint, because the original rows exist only inside the test's transaction. A test never commits this transaction.

### If applying the migration fails

PostgreSQL can undo changes to tables, so a failed upgrade leaves the database as it was before. Stop, show the human developer the type of error and confirm the state of the database. Do not run a downgrade on the development database. A correction of the migration file follows the rules in Group 6 and needs a new approval.

If the command reports an uncertain result, or that the changes were saved but that it did not finish normally, do not run it again. First, read the state of the database with step 4 of V3 for Group 7, and show it to the human developer.

**Files created:** `backend/app/seed.py`, `backend/app/migrate_development.py`, `backend/tests/test_seed_target.py`, `backend/tests/test_migrate_development.py`, `backend/tests/database/test_apply_migrations.py`, `backend/tests/database/test_seed.py`

**Files modified:** `backend/tests/fake_postgres.py`

**Checks:** V3 (only the part for Group 7), V6, V7

## Group 8 – README ✅

**Result:** A beginner can set up the database, add sample data and run the tests with only the README (R39).

**Depends on:** Groups 1 to 7. The README describes only commands that have been run, except for the macOS and Linux commands, which it explicitly marks as untested. In addition, the two Git commands for updates and the update sequence as a whole can be used only after a merge, so V8 records that they are not tested in this phase.

The README uses clear language. Every new PowerShell block is complete, and starts and ends in the `SubTrack` folder. Existing blocks do not have to be changed for this. Each command is explained by what it changes. Internal details, such as savepoints, fingerprints, decision numbers and the approval checkpoints of this project, stay in the specification.

### Steps

1. **Status, technology and structure:**
   - Describe what the project contains after Phase 2, including the six tables, without saying that Phase 2 is merged. User accounts and subscription management are still not implemented.
   - Add Alembic to the technology table.
   - Add these entries to the project structure: `alembic.ini`, `migrations/`, `connection_checks.py`, `migrate_development.py`, `models.py`, `seed.py` and `tests/database/`.
2. **Initial setup:** Keep the existing steps 1 to 4 and add the following steps, so that the order is correct for a new installation:

   | Step | Content |
   |---|---|
   | 1 to 4 (existing) | Get the code, create the settings files, install the backend packages, install the frontend packages |
   | 5. Start the database | Start Docker Desktop, then run `docker compose up -d --wait` |
   | 6. Create the tables | The migration command below |
   | 7. Add sample data (optional) | The seed command below |

   In the step for the settings files, explain that `POSTGRES_DB` and `POSTGRES_HOST` must keep their example values. "Run SubTrack" then describes only the daily start.
3. **Update an existing installation:** Add a section with this order. The settings files are not copied again, because this would overwrite them.
   1. Stop the backend and the frontend with `Ctrl+C` in their terminals. On Windows, running programs can lock package files, so the installation could fail.
   2. Get the latest code from `main`, the branch that the initial setup downloads:

      ```powershell
      git switch main
      git pull --ff-only
      ```

      `--ff-only` lets Git update the branch only if no merge is necessary. If Git reports an error, for example because of local changes, stop and resolve it first. Do not force the update or delete local changes.
   3. Update the backend packages, because an update can add packages, such as Alembic in this phase:

      ```powershell
      cd backend
      .\.venv\Scripts\python.exe -m pip install -r requirements.txt
      cd ..
      ```

   4. Update the frontend packages:

      ```powershell
      cd frontend
      npm.cmd ci
      cd ..
      ```

   5. Start Docker Desktop, then start the database with `docker compose up -d --wait`.
   6. Check with `alembic current` whether a migration is missing, as described below. Run the migration command only if one is.
   7. Start the backend and the frontend again, as described in "Run SubTrack".
4. **Migration command, seed command and tests:** Add the content described below.
5. **Troubleshooting:** Add the entries described below.
6. **macOS and Linux:** The existing table already covers the Python path in the new commands. Add that these systems use `env | cut -d= -f1 | grep -E '^(POSTGRES_|PG)'` to list the names of variables. Also add that a test may fail on macOS because the address `127.0.0.2` is not available there by default, and that `sudo ifconfig lo0 alias 127.0.0.2` adds it until the next restart. State that these commands have not been tested.

### Migration command

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.migrate_development
cd ..
```

The README explains:

- The command creates or updates the tables. It never runs automatically.
- It is needed once during the initial setup, and again only when an update contains a new migration.
- `alembic current` shows whether it is needed. This command only reads:

  ```powershell
  cd backend
  .\.venv\Scripts\python.exe -m alembic current
  cd ..
  ```

  | Result | Meaning |
  |---|---|
  | A revision with `(head)` | The database is up to date, and the migration command is not needed |
  | No error, and no revision or one without `(head)` | A migration is missing |
  | An error | This does not mean that a migration is missing. Fix the error first, then run the command again |

- `alembic current` uses the configured settings without checking the target database. `(head)` therefore describes only the database to which the command actually connected.
- **Do not use `alembic upgrade` or `alembic downgrade` on the development database.** Both follow the settings without checking which database they change. A downgrade also deletes data, and `alembic downgrade base` removes the six application tables and all their data.

**Repeating the migration command:** The approved design contains no check in the command for existing tables. That check is a manual step in V3, before the first migration. The command must accept existing tables, because later phases will add migrations to a database that already has them.

According to the four steps in Group 7, a repetition with nothing to apply should therefore change nothing and end with exit code `0`. This has not been tested, and no approved check covers it. V3 also says that the step is not repeated in Group 9. The README therefore promises no result for an unnecessary repetition and uses `alembic current` instead.

### Target restrictions of both commands

The README explains for the migration command and the seed command:

- Before they change anything, they check that the database is named `subtrack` and that the connection host is `127.0.0.1` or `localhost`. They refuse to connect if a variable is set whose name starts with `PG`, such as `PGHOSTADDR`, and they always connect to `127.0.0.1`.
- **These checks do not guarantee that the PostgreSQL server is physically on this computer.** The port is not checked. With a local port forward, a port on this computer leads to a server on another one. If the database there is also named `subtrack`, the checks can pass, and the command would change that database.
- The commands are intended only for the local development database from this project's Docker setup. They are not safe for remote databases and must not be used while the port in `POSTGRES_PORT` is forwarded to another server.
- If a check fails, the command refuses, changes nothing and names the failed check. It has no option to skip the checks.
- Exit code `0` means success. Exit code `1` means that the command refused or failed. A refusal changes nothing, and a failure before the final commit is undone. In rare cases, the changes were saved but the command did not finish normally. The message then says so. The commit is the moment when PostgreSQL saves all changes.
- **If the connection is lost or you press `Ctrl+C` during the commit, the result is uncertain.** The same applies whenever the command itself reports an uncertain result. PostgreSQL may have saved everything or nothing, although the command reports a failure. The message may not show when the connection was lost, so every connection lost while the command was running is treated this way. Before trying again, start the database and inspect its state:
  - **Migration command:** Run `alembic current`. The table above explains the result.
  - **Seed command:** Run this command, which only reads and shows how many of the two sample users exist:

    ```powershell
    docker compose exec db psql -U subtrack -d subtrack -c "SELECT count(*) FROM users WHERE email IN ('seed.ana@example.com', 'seed.ben@example.com');"
    ```

    If neither sample user existed before the run, `2` means that everything was saved, and `0` means that nothing was saved. If a sample user already existed, the number does not show whether the last run was saved. The same applies to the result `1`. An error does not mean `0`, so fix it first. Afterwards, the seed command can be run again safely, because it adds only missing rows and changes no existing ones.
- A refusal protects other databases. The solution is to correct the settings, not to change the code or use another command.

### Seed command

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed
cd ..
```

The README explains:

- The command is optional, never runs automatically and needs the tables from the migration command.
- It adds invented data for two sample users, and prints how many rows it added to each table. The web page does not show this data yet.
- Running it again adds only missing sample rows, including ones that were deleted. It never changes or deletes existing rows.
- Each sample subscription has a marker in its notes, such as `[seed:ana-video]`. The marker must stay there. If it is removed, the command adds the sample subscription again. If it is copied to another subscription of the same user, the command stops.
- The command also stops if the email of a sample user belongs to an account that it does not recognize as a sample user.
- Nobody can log in as a sample user, because these accounts have no valid password.
- The dates are calculated when a row is added. They become outdated over time, and running the command again does not renew them.

### Tests

The README replaces the statement that no test needs Docker, a running database or a `.env` file. It describes two commands:

| Command after `cd backend` | Runs | Needs |
|---|---|---|
| `.\.venv\Scripts\python.exe -m pytest` | All tests | Installed packages, `.env`, Docker Desktop and the running database |
| `.\.venv\Scripts\python.exe -m pytest --ignore=tests/database` | Only the tests without PostgreSQL | Installed packages |

It also explains:

- The database tests use a separate database named `subtrack_test`, which they create themselves. They do not use the data in `subtrack`.
- **Every run with database tests deletes everything in `subtrack_test`.** Never keep data there.
- **Do not run the database tests while the port in `POSTGRES_PORT` is forwarded to another server.** The tests check the database name and the host, but not the port. They do not guarantee that the PostgreSQL server is physically on this computer, even if the host is `127.0.0.1` or `localhost`. With a local port forward, they could create `subtrack_test` on the other server, or delete everything in it if it already exists there.
- **Never start two runs at the same time. Nothing prevents this automatically, and they can disturb each other.** This applies to runs with database tests.
- Without PostgreSQL, the first command fails on purpose, so that missing database tests are noticed.

### Troubleshooting entries

| Problem | Solution in the README |
|---|---|
| `No module named alembic` | Install the backend packages again |
| The migration or seed command refuses its target | Compare `POSTGRES_DB` and `POSTGRES_HOST` in `.env` with `.env.example`. Then check whether a variable in the terminal overrides them, with the command below. A new terminal removes variables that were set only in the old one. No variable whose name starts with `PG` may be set |
| The migration or seed command cannot reach the database | Start Docker Desktop and the database |
| The connection is lost while the migration or seed command is running | The result is uncertain. Inspect the state of the database as described above before trying again |
| The migration command fails for another reason | Read the message. It says whether the changes were undone, were saved, or whether the result is uncertain. Do not run a downgrade and do not delete the database |
| The seed command stops with a database error | Check with `alembic current` whether the tables have been created |
| The seed command stops because of a marker or a sample user | Undo the change to the sample data. Do not change an account that is not a sample user |
| The database tests cannot reach PostgreSQL | Start the database, or run only the tests without PostgreSQL |
| The database tests refuse the configured target | `POSTGRES_HOST` must be `127.0.0.1` or `localhost`. `POSTGRES_DB` must not be `subtrack_test` or `postgres`, because the development database needs its own name. Restore the example values of both settings, then check for overriding variables with the command below. Do not change or bypass the checks |

This command shows only the names of variables, never their values:

```powershell
Get-ChildItem Env: | Where-Object { $_.Name -like 'POSTGRES_*' -or $_.Name -like 'PG*' } | Select-Object -ExpandProperty Name
```

**Files modified:** `README.md`

**Checks:** V8

## Group 9 – Final validation and handover ✅

**Result:** Phase 2 is ready for human review.

1. Run every check in `validation.md` and record the actual results.
2. Confirm that no secrets or later-phase features are included.
3. Provide the handover report required by `CLAUDE.md`.

**Files modified:** `docs/specs/phase-02-database-schema/plan.md`, `docs/specs/phase-02-database-schema/validation.md`

**Checks:** V1 to V9

## Commits

Commits are small, follow the groups and are created only with the human developer's approval. Claude does not push or create pull requests. The roadmap marks Phase 2 as complete only after its pull request has been merged.

## References

- [PostgreSQL: Connection status functions](https://www.postgresql.org/docs/current/libpq-status.html), for `PQhostaddr`
- [Psycopg: `pq` module](https://www.psycopg.org/psycopg3/docs/api/pq.html), for `hostaddr` and the required libpq version
- [Alembic changelog](https://alembic.sqlalchemy.org/en/latest/changelog.html)
- [Alembic on PyPI](https://pypi.org/project/alembic/)
