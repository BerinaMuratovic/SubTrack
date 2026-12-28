# Phase 2 – Database Schema: Requirements

**Status:** Approved on 2026-12-27

**Revised after this approval:** The approval above does not cover the following later revisions. Each was reviewed and approved separately.

- **R6:** `sent_at` is explicitly marked as optional. Approved on 2026-12-27.
- **R17:** new whitespace rule for `password_hash`, `name` and `service_name`, and its explanation. Approved on 2026-12-27.
- **D19:** new decision for `GENERATED ALWAYS AS IDENTITY`, and the reference to it in section 3.1. Approved on 2026-12-27.
- **Section 4.1, steps 2 and 3:** the command refuses to connect if `PGHOSTADDR` is set, and it always connects to `127.0.0.1`. Approved on 2026-12-28.
- **Section 4.1, step 6 and scope:** an unconfirmed commit is reported as an uncertain result, and the protection also applies to the migration command. Approved on 2026-12-28.

**Roadmap phase:** Phase 2 – Database Design and Implementation

## 1. Goal

Design and create the relational database for SubTrack: six tables with enforced rules, migrations that create and change them, sample data for development, and tests that prove the rules work. This phase adds no features that users can see.

## 2. Scope

### In scope

- Six database tables, including users, with their relationships, constraints and indexes.
- SQLAlchemy models that describe the tables.
- Alembic migrations that create and remove the schema.
- A seed script with invented data for development.
- Database tests that run against PostgreSQL in a separate test database.
- README instructions for migrations, seed data and database tests.
- Updating the outdated Phase 1 notes in the roadmap and README (D10).

### Out of scope

| Topic | Phase |
|---|---|
| Registration, login, logout, password hashing and access control | 3 |
| Changing the 0.5-second connection pool limit (D8) | 3 |
| API endpoints, input validation, renewal-date and spending calculations | 4 |
| Pages and forms | 5 |
| Creating and sending reminders | 6 |
| MCP tools | 7 |
| Document upload, retrieval and RAG tables | 8 |
| Production database and automated migrations during deployment | 9 |

Bank integrations, automatic cancellation, invoice import, shared groups and currency conversion are not part of the project.

## 3. Requirements

References such as D1 point to the approved decisions in section 4.

### 3.1 Tables

Every column is required unless it is marked as optional. Every `id` is a `BIGINT` primary key that PostgreSQL numbers automatically (D19), and columns that refer to an `id` are also `BIGINT`. Columns ending in `_at` are `TIMESTAMPTZ`. PostgreSQL fills in `created_at` when a row is created, and `updated_at` starts with the same value.

- **R1.** `users` stores one private account per person.

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key |
  | `email` | `VARCHAR(254)` | Unique |
  | `password_hash` | `VARCHAR(255)` | Never contains an actual password |
  | `reminders_enabled` | `BOOLEAN` | Default `true` |
  | `created_at`, `updated_at` | `TIMESTAMPTZ` | |

- **R2.** `categories` stores each user's own groups for subscriptions (D3).

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key |
  | `user_id` | `BIGINT` | Owner |
  | `name` | `VARCHAR(50)` | Unique per user, ignoring capitals (R12) |
  | `created_at` | `TIMESTAMPTZ` | |

- **R3.** `subscriptions` stores the services that a user pays for.

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key |
  | `user_id` | `BIGINT` | Owner |
  | `category_id` | `BIGINT` | Optional |
  | `service_name` | `VARCHAR(100)` | The same name may appear more than once |
  | `price` | `NUMERIC(10,2)` | Price for one billing cycle |
  | `currency` | `VARCHAR(3)` | |
  | `billing_cycle` | `VARCHAR(20)` | |
  | `next_renewal_date` | `DATE` | Optional unless the status is `active` |
  | `status` | `VARCHAR(20)` | Default `active` |
  | `notes` | `TEXT` | Optional |
  | `created_at`, `updated_at` | `TIMESTAMPTZ` | |

- **R4.** `reminder_rules` stores a user's reusable reminder preferences, such as "7 days before".

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key |
  | `user_id` | `BIGINT` | Owner |
  | `days_before` | `SMALLINT` | Unique per user |
  | `created_at` | `TIMESTAMPTZ` | |

- **R5.** `subscription_reminder_rules` connects subscriptions with reminder rules.

  | Column | Type | Rules |
  |---|---|---|
  | `subscription_id` | `BIGINT` | Part of the primary key |
  | `reminder_rule_id` | `BIGINT` | Part of the primary key |
  | `user_id` | `BIGINT` | Owner of both the subscription and the rule |

- **R6.** `reminder_notifications` records reminders, so that Phase 6 can avoid sending the same one twice.

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key |
  | `subscription_id` | `BIGINT` | |
  | `renewal_date` | `DATE` | |
  | `days_before` | `SMALLINT` | Copied from the rule, so that the history survives rule changes |
  | `status` | `VARCHAR(20)` | Default `pending` |
  | `sent_at` | `TIMESTAMPTZ` | Optional. Must contain a time when the status is `sent`, and must be `NULL` when it is `pending` or `failed` |
  | `created_at` | `TIMESTAMPTZ` | |

### 3.2 Relationships

- **R7.** The schema contains these relationships:

  | Relationship | Type |
  |---|---|
  | One user has many categories | One-to-many |
  | One user has many subscriptions | One-to-many |
  | One user has many reminder rules | One-to-many |
  | One category has many subscriptions | One-to-many |
  | One subscription has many reminder notifications | One-to-many |
  | Subscriptions and reminder rules, through `subscription_reminder_rules` | Many-to-many |

- **R8.** The foreign keys are:

  | Table | Columns | Refer to | When the referenced row is deleted |
  |---|---|---|---|
  | `categories` | `user_id` | `users (id)` | Delete the category |
  | `subscriptions` | `user_id` | `users (id)` | Delete the subscription |
  | `subscriptions` | `user_id`, `category_id` | `categories (user_id, id)` | Empty only `category_id` |
  | `reminder_rules` | `user_id` | `users (id)` | Delete the rule |
  | `subscription_reminder_rules` | `user_id`, `subscription_id` | `subscriptions (user_id, id)` | Delete the connection |
  | `subscription_reminder_rules` | `user_id`, `reminder_rule_id` | `reminder_rules (user_id, id)` | Delete the connection |
  | `reminder_notifications` | `subscription_id` | `subscriptions (id)` | Delete the notification |

### 3.3 Ownership

A foreign key with two columns is called a composite foreign key. It checks the record and its owner together, so PostgreSQL itself rejects connections between different users' data.

- **R9.** A subscription can refer only to a category of the same user.
- **R10.** A subscription can be connected only to a reminder rule of the same user, whichever `user_id` the connection contains.
- **R11.** `categories`, `subscriptions` and `reminder_rules` each have the constraint `UNIQUE (user_id, id)`. PostgreSQL requires it for the composite foreign keys.
- **R12.** Category names are unique per user, ignoring capitals. This is a unique expression index, because a table constraint cannot contain an expression:

  ```sql
  CREATE UNIQUE INDEX uq_categories_user_id_lower_name
      ON categories (user_id, lower(name));
  ```

- **R13.** Deleting a category keeps its subscriptions and their owner. The composite foreign key uses `ON DELETE SET NULL (category_id)`, because a plain `SET NULL` would also try to empty `user_id`.
- **R14.** A category or reminder rule that is in use cannot be moved to another user.
- **R15.** Deleting a user deletes all of that user's data and no data of other users.
- **R16.** The models must not weaken these rules. Assigning a category in Python never changes a subscription's owner, and deleting a category in Python follows R13.

These rules prevent wrong connections, but the database does not know who is logged in. From Phase 3 on, the backend must also limit every query to the current user.

### 3.4 Data rules

- **R17.** PostgreSQL enforces these conditions with `CHECK` constraints:

  | Table | Rule | Condition |
  |---|---|---|
  | `users` | Lowercase email | `email = lower(email)` |
  | `users` | Basic email format | `email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'` |
  | `users` | Password hash is not blank | `password_hash ~ '[^[:space:]]'` |
  | `categories` | Name is not blank | `name ~ '[^[:space:]]'` |
  | `subscriptions` | Service name is not blank | `service_name ~ '[^[:space:]]'` |
  | `subscriptions` | Price is finite and not negative | See R18 |
  | `subscriptions` | Currency format | `currency ~ '^[A-Z]{3}$'` |
  | `subscriptions` | Billing cycle (D5) | `billing_cycle IN ('weekly', 'monthly', 'quarterly', 'yearly')` |
  | `subscriptions` | Status | `status IN ('active', 'paused', 'cancelled')` |
  | `subscriptions` | Active subscriptions have a renewal date | `status <> 'active' OR next_renewal_date IS NOT NULL` |
  | `reminder_rules` | Days before renewal | `days_before BETWEEN 0 AND 60` |
  | `reminder_notifications` | Days before renewal | `days_before BETWEEN 0 AND 60` |
  | `reminder_notifications` | Status | `status IN ('pending', 'sent', 'failed')` |
  | `reminder_notifications` | Sending time only when sent | `(status = 'sent') = (sent_at IS NOT NULL)` |

  "Not blank" means that the text contains at least one character that PostgreSQL's POSIX class `[:space:]` does not classify as whitespace. Empty text and text that consists only of characters in this class are rejected. The class includes spaces, tabs and newlines, but also other characters, and its exact contents can depend on the database's locale settings. The rule guarantees nothing about characters outside this class, for example whether they are visible.

- **R18.** Prices are finite and not negative. Zero is allowed, for example for a free plan. `NaN` ("not a number") needs its own condition, because PostgreSQL treats it as greater than every other number.

  ```sql
  CONSTRAINT ck_subscriptions_price_finite_non_negative CHECK (
      price >= 0
      AND price <> 'NaN'::numeric
      AND price <> 'Infinity'::numeric
  )
  ```

  `NUMERIC(10,2)` already rejects infinity because of its limited size. The condition states the rule clearly and still applies if the type changes later.

- **R19.** These combinations are unique:
  - `users`: `email`.
  - `categories`: `user_id` and the lowercase name (R12).
  - `reminder_rules`: `user_id` and `days_before`.
  - `subscription_reminder_rules`: `subscription_id` and `reminder_rule_id`, as the primary key.
  - `reminder_notifications`: `subscription_id`, `renewal_date` and `days_before`, so that the same reminder is recorded only once.
- **R20.** Every constraint and index has a fixed, descriptive name, so that migrations can refer to it and errors are understandable.

The email rule finds obvious mistakes but does not prove that an address exists. The currency rule checks only the format, so `ABC` is accepted. More thorough validation in the backend belongs to Phases 3 and 4.

### 3.5 Indexes

- **R21.** In addition to the indexes that PostgreSQL creates for primary keys and unique rules, the schema has these indexes:

  | Index on | Purpose |
  |---|---|
  | `subscriptions (user_id, next_renewal_date)` | A user's upcoming renewals |
  | `subscriptions (user_id, category_id)` | Subscriptions in a category, and deleting a category |
  | `subscription_reminder_rules (user_id, reminder_rule_id)` | Subscriptions that use a rule, and deleting a rule |

### 3.6 Models and migrations

- **R22.** The tables are described by SQLAlchemy models, separate from routes and services.
- **R23.** The schema is created and changed only through Alembic migrations (D9).
- **R24.** The first migration builds the complete schema in an empty database. It can be undone and applied again.
- **R25.** After all migrations have been applied, the database matches the models.
- **R26.** Migrations use the existing backend settings. No Alembic file contains credentials.
- **R27.** Migrations run only when a developer starts them, not when the backend starts.
- **R28.** Generated migrations are reviewed before use. After a migration has been merged, it is not edited. Later changes use a new migration.

### 3.7 Seed data

- **R29.** One documented command adds invented development data. It never runs automatically.
- **R30.** The data contains two users and shows:
  - All billing cycles and statuses.
  - Categories, and a subscription without a category.
  - Reminder rules used by several subscriptions.
  - Reminder notifications with every status.
  - The same category name used by both users.
- **R31.** Email addresses use `example.com`, and renewal dates are relative to the current day.
- **R32.** Running the command again creates no duplicates.
- **R33.** The seed users cannot log in. Their `password_hash` contains a marker that is not a valid hash, and no password is written in the code.

### 3.8 Database tests

- **R34.** Database tests run against PostgreSQL in a separate database named `subtrack_test` (D7). They never read or change the development database and stop if they are pointed at it.
- **R35.** The tests do not affect each other, because each one leaves no data behind.
- **R36.** If PostgreSQL is not running, the database tests fail with a clear message. They are not silently skipped.
- **R37.** The 33 tests from Phase 1 still pass without PostgreSQL.
- **R38.** The tests cover at least:

  | Topic | What is proven |
  |---|---|
  | Migrations | R24 and R25 |
  | Valid data | Each kind of row can be saved and loaded, including exact prices |
  | Relationships | One-to-many, and many-to-many in both directions |
  | Ownership | R9, R10, R14 and R16 |
  | Deletion | R13 and R15, through SQL and through the models |
  | Data rules | Each rule in R17 and R18 rejects invalid values and accepts values at its limits |
  | Unique rules | Each rule in R19, including category names that differ only in capitals |
  | Seed data | R30 and R32 |

### 3.9 Documentation

- **R39.** The README explains how to apply migrations, add the seed data and run the database tests in Windows PowerShell. Differences for macOS and Linux are noted.
- **R40.** Before implementation starts, the roadmap marks Phase 1 as complete and the outdated Phase 1 text in the README is corrected, as a separate commit (D10).

## 4. Approved decisions

Approved by the human developer on 2026-12-27.

| Decision | Approved choice | Reason |
|---|---|---|
| **D1. Many-to-many relationship** | Subscriptions and reminder rules. | It supports the approved reminder preferences. Several categories per subscription would count spending twice. |
| **D2. Notification table** | `reminder_notifications` is created in this phase and used from Phase 6. | The schema has five tables even without counting the connecting table. |
| **D3. Categories** | Each user has their own. | Ownership is simple, and users can edit their categories freely. |
| **D4. Deleting a category** | Its subscriptions are kept without a category. | Removing a group must not remove data about payments. |
| **D5. Billing cycles** | Weekly, monthly, quarterly and yearly. | They cover the usual cases without complicated rules. |
| **D6. Currencies** | Totals are shown separately for each currency, without conversion. | Conversion needs exchange rates, which are not part of the project. |
| **D7. Database tests** | They need PostgreSQL and use `subtrack_test`. | Only PostgreSQL can prove that its rules work. |
| **D8. Connection pool limit** | The 0.5-second limit stays in Phase 2 and is reconsidered in Phase 3. | Phase 2 adds no requests that use the tables. This replaces the Phase 1 note that assigned the decision to Phase 2. |
| **D9. Alembic** | Added to `requirements.txt` with an exact version. | The constitution already requires it for migrations. |
| **D10. Phase 1 notes** | The roadmap and README are updated first, in a separate commit. | Documentation must describe the actual project. |
| **D11. Ownership** | Composite foreign keys enforce it in the database. | A mistake in the code cannot connect data of different users. |
| **D12. Alembic version (Q1)** | `plan.md` proposes one exact version after checking its compatibility with Python 3.14 and SQLAlchemy 2.1.10. The installation during implementation verifies it. | Every installation gives the same result. The version itself is approved with the plan. |
| **D13. Creating `subtrack_test` (Q2)** | The test setup creates the database if it is missing. | No manual step is needed. |
| **D14. Test credentials (Q3)** | Only the database tests read the existing settings, and they replace the database name with `subtrack_test`. | Credentials are defined only once. The Phase 1 tests still never read `.env`. |
| **D15. Test commands (Q4)** | The normal `pytest` command includes the database tests. A second documented command runs only the tests that need no PostgreSQL. | The database tests are not forgotten. |
| **D16. Changing `updated_at` (Q5)** | SQLAlchemy sets it when a row is edited. A direct SQL change does not update it. | This is simpler than a database trigger. |
| **D17. Repeating the seed command (Q6)** | Existing rows are left unchanged, and only missing rows are added. | A developer's own changes are not overwritten. |
| **D18. Protecting other databases from seed data (Q7)** | The seed command compares the actual connection configuration with an approved target that is fixed in its code, as described in section 4.1. | Checking only whether the host is local does not identify the right database, and configuration must not decide which target is safe. |
| **D19. Automatic IDs** | Every `id` column uses `GENERATED ALWAYS AS IDENTITY`. PostgreSQL rejects an `INSERT` that supplies its own `id`, unless the SQL explicitly contains `OVERRIDING SYSTEM VALUE`. PostgreSQL also rejects an UPDATE that assigns an identity column any value other than DEFAULT. | With `GENERATED BY DEFAULT`, an ID chosen by code could later cause a duplicate key error, because PostgreSQL's counter does not notice it. |

### 4.1 Protection of the seed command (D18)

The protection keeps two things separate:

- **Approved target:** constants in the seed script that define which database is safe. They are the database name `subtrack` and the hosts `127.0.0.1` and `localhost`. Environment variables, `.env` and command options never change them.
- **Actual connection configuration:** the values in the backend's existing `Settings` object, which come from environment variables or the root `.env` file. The relevant fields are `postgres_db` (`POSTGRES_DB`) and `postgres_host` (`POSTGRES_HOST`).

The configuration is only checked and never decides what is safe. The command performs these steps in order:

| Step | Action | If it fails |
|---|---|---|
| 1 | Load the existing `Settings` object once | Stop without connecting |
| 2 | Compare the configuration with the approved target, in this order. First, `settings.postgres_db` is exactly the approved database name. Second, `settings.postgres_host` is exactly one of the approved hosts. Third, no environment variable is set whose name starts with `PG`. This includes `PGHOSTADDR`, even with a local address, and `PGOPTIONS`. The first check that fails stops the command and is named in the message. All three must pass before a connection is created | Stop without connecting |
| 3 | Open one connection with the same settings, but always to the address `127.0.0.1`, even if the configured host is `localhost` | Stop without trying another database |
| 4 | Verify that PostgreSQL reports the approved name for the connected database | Close the connection without writing |
| 5 | Verify that the peer address of the actual client socket is `127.0.0.1` or `::1` | Close the connection without writing |
| 6 | Add all seed data through this same connection in one transaction. Directly before the commit, verify that this transaction is still open and has not failed. Then send `COMMIT` once | It depends on when the failure occurs, as described below the table |

For a failure in step 6, four cases are distinguished. Pressing `Ctrl+C` counts as a failure in each of them:

- **Before `COMMIT` is sent:** The command rolls the transaction back, so nothing is saved. If the connection is lost at this point, PostgreSQL discards the open transaction itself.
- **The transaction has ended unexpectedly, or its state is not clear, directly before the commit:** The command does not send `COMMIT`. It reports the outcome as uncertain, because it does not know how the transaction ended.
- **After `COMMIT` has been sent, but before PostgreSQL has confirmed it:** The outcome is uncertain. PostgreSQL has saved either all of the seed data or none of it, and a rollback is no longer possible. The command reports the outcome as uncertain, and claims neither that the data was saved nor that it was undone. It does not log in again or repeat the step.
- **After PostgreSQL has confirmed `COMMIT`:** The data is saved. If a later step fails, such as closing the connection or showing the report, the command says that the data was saved but that it did not finish normally. It never says that anything was undone.

If the command cannot tell whether `COMMIT` was sent, it treats the outcome as uncertain.

- There are no default values, no fallback to another database and no option to skip the checks.
- A rejected command explains which check failed and ends with exit code `1`. A successful command ends with exit code `0`. Every failure ends with exit code `1`, also if it occurs after the data was saved. The message then says so.
- The only exception is `Ctrl+C` while Python is still loading the command or is already ending it. The command cannot catch it at these moments, so neither the exit code `1` nor a message of the command is guaranteed. While Python is loading, no connection has been opened and nothing has been changed. While Python is ending, the command has already reported its result.
- Messages never contain the username, the password, a connection address or a rejected value. Database errors are reported only by their type. The command never prints the original message or the traceback of an error that it catches. The same applies to log messages and warnings of the libraries: the command shows only the name of the library, the severity and the type of the error or warning. Logging is not switched off.
- A warning or error that a library only logs before the commit is confirmed is shown as information and does not stop the command. After the confirmed commit, it counts as a step that failed later.
- The checks belong to the command. The function that adds the rows receives an open connection, so the tests can use it with `subtrack_test` without an exception in the command.
- Tests cover an allowed target, each rejected check, the absence of credentials in the output, and that changed environment variables cannot change the approved target.
- The migration command for the development database, `python -m app.migrate_development`, uses steps 1 to 5 unchanged. Instead of adding seed data in step 6, it applies the migrations through the same connection in one transaction. The same check directly before the commit and the same rules for failures and messages apply.

**Limitation:** Step 5 is an additional safeguard and does not prove where the server is physically located. If a local port is forwarded to another computer, the connection still appears to be local. If the database there is also named `subtrack`, every check passes. For this reason, the production database gets a different name in Phase 9. The port is not checked, so another local PostgreSQL server with a database named `subtrack` would also be accepted.

## 5. Open questions

Q1 to Q7 have been answered and are recorded as D12 to D18. The following questions are still open.

### To confirm with the course

- **Q8.** Does a connecting table count towards the required five tables? The design meets the requirement in both cases.
- **Q9.** Seed data is a course requirement that the constitution and roadmap do not mention. Should they be updated?

### For later phases

- **Q10.** How is the renewal date calculated for subscriptions that renew on the last days of a month? Phase 4 decides this and may need an additional column.
- **Q11.** Which time zone decides when a reminder is due? Phase 6 decides this and may need an additional column.

## 6. Assumptions

- **A1.** PostgreSQL 17 runs through the existing Docker Compose setup. Emptying a single column with `ON DELETE SET NULL (category_id)` needs PostgreSQL 15 or later.
- **A2.** The development database contains no tables, so no existing data needs to be migrated.
- **A3.** The course requires at least five self-designed tables including users, a one-to-many and a many-to-many relationship, migrations, seed data and meaningful database tests.

## 7. Acceptance summary

Phase 2 meets its requirements when:

- The migrations build the six tables in an empty database, and can be undone and applied again.
- The database matches the models.
- PostgreSQL rejects invalid data and connections between different users' data.
- The seed command works, and running it again creates no duplicates.
- All database tests pass, and the Phase 1 tests still pass without PostgreSQL.
- The README explains the new commands.
- No functionality from later phases has been added.

Detailed checks will be defined in `validation.md`.
