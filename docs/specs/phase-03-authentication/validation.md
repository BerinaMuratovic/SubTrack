# Phase 3 – Authentication and Authorization: Validation

**Status:** Approved on 2026-12-29

Phase 3 is ready for review only when every check below passes.

## Notes

- All tests with tables use only `subtrack_test`. No check runs a downgrade on `subtrack` or deletes the Docker volume.
- `POSTGRES_PORT` must not be forwarded to another server while the database tests or the migration command run.
- If a check fails or gives an unexpected result, work stops, and the result is reported. Tests are not changed or removed to make them pass.
- Passwords, tokens and connection addresses are never recorded in the results.

## V1 – Documentation order

- [ ] The specification is committed first, then the roadmap, then the first code.
- [ ] The roadmap contains exactly the changes from R42.

## V2 – Packages and setting

- [ ] `argon2-cffi` is the only new line in `requirements.txt`, and `react-router` is the only new direct package in `package.json`.
- [ ] `pip check` finds no problems.
- [ ] Without `SESSION_COOKIE_SECURE`, the settings are refused, and the message shows no values.

`react-router` is added in Group 7. At the end of Group 2, only the other points are checked.

## V3 – Migration `0002`

- [ ] The human developer has reviewed the file. It contains no command that changes an existing table or row.
- [ ] `0001_create_schema.py` has no difference to `main`.
- [ ] In `subtrack_test`, upgrade, downgrade and repeated upgrade work, and existing rows in the six tables stay the same.
- [ ] Every migration test uses the checked connection to `subtrack_test`. No downgrade was run on `subtrack`.
- [ ] The database matches the requirements and the models.

## V4 – Passwords

- [ ] New passwords: 14 and 129 characters are refused, 15 and 128 accepted.
- [ ] Spaces are kept, including those at the beginning and end.
- [ ] A wrong password, damaged hashes and the sample users' marker are rejected without an error.
- [ ] Submitted passwords appear in no response and no log, including after invalid input and unexpected errors.

## V5 – Registration, login and sessions

- [ ] Registration saves the user and session together, or neither.
- [ ] A duplicate email gives `409`, also with other capitals and with two registrations at the same moment.
- [ ] An unknown email, a wrong password and an invalid hash give exactly the same response, and a hash is calculated each time.
- [ ] The database contains only the hash of the token. The token appears only in the cookie.
- [ ] The cookie has the required properties with both values of the setting.
- [ ] An expired session is refused, and it is deleted at the user's next login.
- [ ] The only active session that a login or registration deletes is the one of the submitted cookie. Without a cookie, or with an unknown one, it deletes no active session. A failed attempt changes none.
- [ ] After a registration with a duplicate email, the session of the submitted cookie is still valid.
- [ ] If an error occurs after the old session was deleted but before everything is saved, no new user or session exists, and the old session is still valid. This is tested for registration and login.
- [ ] After logout, the old token is refused, and other sessions still work.

## V6 – Authorization and request protection

- [ ] `/auth/me` gives `401` without a valid session.
- [ ] Two users each see only their own account, even if a request contains the other user's ID.
- [ ] A listed or missing `Origin` header is accepted. Another address and `null` give `403` and change nothing.
- [ ] A request without `Origin` still needs a valid session for `/auth/me`.

The `Origin` check and `SameSite` cookies are layers of protection. Passing these tests does not prove that every kind of request is safe (R22).

## V7 – Database availability

- [ ] No database connection is in use while a password is hashed or checked.
- [ ] If the database is unavailable, registration and login give `503` without internal details, and so do logout and `/auth/me` with a session cookie. Without a cookie, logout gives `204` and `/auth/me` gives `401`.
- [ ] The pool limit is still `0.5`, and `/health` works as before.
- [ ] The application creates only one engine, in `main.py`, and all endpoints use it.

## V8 – Development database

- [ ] The human developer approved applying the migration.
- [ ] The migration command ends with exit code `0`, and `alembic current` shows `0002 (head)`.
- [ ] Row counts and fingerprints of the six existing tables are identical before and after.
- [ ] `sessions` exists and is empty directly after the migration.

The migration is applied only once, in Group 6. Group 9 only reads the state.

## V9 – Frontend

- [ ] `npm.cmd run build` succeeds.

The human developer tests these points in the browser:

| Test | Expected result |
|---|---|
| Open `/` without login | You are sent to `/login` |
| Register with a short password | Clear message, no account |
| Register correctly | The start page shows your email |
| Reload the page | You stay logged in |
| Open `/login` while logged in | You are sent to `/` |
| Log out, then open `/` | You are sent to `/login` |
| Log in with a wrong password | General error message |
| Log in with two browsers, log out in one | The other stays logged in |
| Stop the database, then the backend | The right availability message appears, and you are not treated as logged out |
| Browser tools: cookies and local storage | The cookie is `HttpOnly`, and no password or token is in local storage |

- [ ] All ten tests gave the expected result.

## V10 – Complete test suite and README

- [ ] All tests pass and none are skipped. No Phase 1 or Phase 2 test was removed or weakened.
- [ ] Without PostgreSQL, the other tests pass, and the database tests fail with a clear message.
- [ ] The test suite changes nothing in `subtrack`.
- [ ] The README matches the actual commands and files, and the human developer could follow it.

## V11 – Scope and final review

- [ ] Only Phase 3 files changed, and none contains a secret.
- [ ] There are no subscription or category endpoints or other features from later phases.
- [ ] The human developer has reviewed and understood the changes.

## Results

Completed during Group 9 with the actual results.

| Check | Result | Date | Notes |
|---|---|---|---|
| V1 | Passed | 2026-12-30 | The order is specification, roadmap, first code. The roadmap contains exactly the changes from R42. |
| V2 | Passed | 2026-12-30 | `argon2-cffi==25.1.0` and `react-router` `8.5.5` are the only new direct packages. `pip check` found no problems. The tests of the setting passed in the complete suite. |
| V3 | Passed | 2026-12-30 | The human developer reviewed `0002` in Group 3, and it has not changed since. `0001` has no difference to `main`. The migration tests passed in the complete suite. No downgrade was run on `subtrack`. |
| V4 | Passed | 2026-12-30 | Its tests passed in the complete suite. |
| V5 | Passed | 2026-12-30 | Its tests passed in the complete suite. |
| V6 | Passed | 2026-12-30 | Its tests passed in the complete suite. |
| V7 | Passed | 2026-12-30 | The pool limit is `0.5`. The web application creates one engine, in `main.py`, and all endpoints use it. The other points passed in the complete suite. |
| V8 | Passed | 2026-12-30 | The migration was applied once in Group 6, with exit code `0` and unchanged data. In Group 9, `alembic current` showed `0002 (head)`. |
| V9 | Passed | 2026-12-30 | The build succeeded. The human developer ran the ten browser tests in Group 7, and all gave the expected result. |
| V10 | Passed | 2026-12-30 | 667 passed, 0 failed, 0 skipped. Without PostgreSQL, 377 passed, and the 290 database tests failed with a clear message. `subtrack` stayed unchanged. The human developer could follow the README. |
| V11 | Passed | 2026-12-30 | 52 changed files, all belonging to Phase 3. No secrets and no features from later phases found. The human developer confirmed the review. |

### State of `subtrack` in Group 9

| Table | Rows | Compared with Group 6 |
|---|---|---|
| `users` | 3 | The two sample users are unchanged. The browser tests added `group7.test@example.com`. |
| `categories` | 4 | Unchanged |
| `subscriptions` | 6 | Unchanged |
| `reminder_rules` | 3 | Unchanged |
| `subscription_reminder_rules` | 5 | Unchanged |
| `reminder_notifications` | 4 | Unchanged |
| `sessions` | 0 | Empty after the final logout |

The rows, fingerprints and structure were identical before and after the test runs.

### Approvals and confirmations in Group 9

An approval only allowed a step to run. It does not say that the step passed.

| Approved by the human developer on 2026-12-30 | Scope |
|---|---|
| Part A | Repository checks, read-only checks of `subtrack` and one build of the frontend |
| Part B | Both test runs, including stopping and restarting the database and the rebuild of `subtrack_test` |
| Part C | Recording these results and marking Group 9 in `plan.md` |

These approvals do not include pushing the branch, creating or merging the pull request, or marking Phase 3 as complete in the roadmap.

The human developer also confirmed that:

- The PostgreSQL port was not forwarded to another server before Part B.
- They reviewed the finished README and could follow the instructions.
- They have reviewed the Phase 3 changes and understand the main architecture and functionality.
- The password in the tests is invented, and they do not use it anywhere.

### Notes and limitations

- Part B was delayed because the backend and frontend were still running, and because an uncommitted `.vscode` folder appeared after a restart of the computer. No test had run before these points were resolved.
- Both test runs used the additional option `-p no:cacheprovider`, so that pytest saves no cache files. It does not change which tests run.
- Two older tests were renamed because there are now seven tables. No test was removed or weakened.
- The seed command and Alembic create their own engines. They are separate commands and not part of the running web application.
- The search for secrets found only invented test values and labels. Claude did not compare them with the real password, because it does not read `.env`.
- The frontend has no automated tests in this phase (R40).
- There is no limit on login attempts yet. It must be implemented and tested in Phase 9 before public deployment.
