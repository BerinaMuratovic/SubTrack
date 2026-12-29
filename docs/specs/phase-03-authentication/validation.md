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
| V1 | Not run | | |
| V2 | Not run | | |
| V3 | Not run | | |
| V4 | Not run | | |
| V5 | Not run | | |
| V6 | Not run | | |
| V7 | Not run | | |
| V8 | Not run | | |
| V9 | Not run | | |
| V10 | Not run | | |
| V11 | Not run | | |
