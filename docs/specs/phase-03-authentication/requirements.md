# Phase 3 – Authentication and Authorization: Requirements

**Status:** Approved on 2026-12-29

**Roadmap phase:** Phase 3 – Authentication and Authorization

## 1. Goal

People can create an account, log in and log out. The backend knows which user sends a request, and later phases can rely on this to protect private data.

## 2. Scope

### In scope

- Registration, login, logout and reading your own account.
- Password hashing and sessions stored in the database.
- One reusable check for the current user.
- Simple registration and login pages, and a protected start page.
- Tests, README and roadmap updates.

### Out of scope

| Topic | When |
|---|---|
| Subscription and category endpoints | Phase 4 |
| Final page design and dashboard | Phase 5 |
| Login for n8n and MCP | Phases 6 and 7 |
| Limit on login attempts | Phase 9, before public deployment |
| Email verification, password reset or change, account deletion, login with Google, two-factor login, admin roles, background cleanup of sessions | Not planned |

## 3. Requirements

References such as D1 point to the approved decisions in section 4.

### 3.1 Accounts

- **R1.** A person registers with an email and a password. Successful registration also logs them in.
- **R2.** Emails have at most 254 characters, contain only ASCII characters, match the format required by the database and are stored in lowercase. Spaces before and after the email are removed. Emails are not verified.
- **R3.** If the email is already registered, the API says so and creates nothing. This also applies if two registrations arrive at the same moment (D9).
- **R4.** The user and the first session are saved together or not at all.

### 3.2 Passwords

- **R5.** A new password has 15 to 128 characters. Spaces and passphrases are allowed, and no character types are required (D6).
- **R6.** Passwords are used exactly as entered. They are never trimmed, shortened or changed in any other way.
- **R7.** Passwords are hashed with Argon2id from the `argon2-cffi` package (D2). The plan defines its settings.
- **R8.** No password appears in a response, log message or error, or in the database. This includes validation errors.
- **R9.** A stored hash that is invalid or damaged, including the marker of the sample users, counts as a failed login and never causes a server error.

### 3.3 Login and logout

- **R10.** An unknown email, a wrong password and an invalid stored hash all give the same response. A hash calculation takes place in each case, so that the response time does not clearly reveal which accounts exist.
- **R11.** Login does not apply the 15-character minimum, but rejects more than 128 characters.
- **R12.** Every successful login or registration creates a new session. If the request contains a session cookie, the session that belongs to this cookie is deleted in the same transaction. The backend recognizes the browser only by this cookie and uses no other information about the device. Sessions on other devices and in other browsers stay active. A failed login or registration changes no session. Deleting the old session and creating the new user and session either all succeed or are all undone. If a registration fails for any reason, including a duplicate email, the session of the submitted cookie stays valid. The same applies to a failed login.
- **R13.** Logout deletes only the current session in the database and removes the cookie. The old token stops working immediately.
- **R14.** Logging out without a valid session also succeeds.

### 3.4 Sessions

- **R15.** Migration `0002` creates the table `sessions` (D1), with an index on `user_id`. It changes no existing table or row. Migration `0001` is not edited.

  | Column | Type | Rules |
  |---|---|---|
  | `id` | `BIGINT` | Primary key, numbered automatically |
  | `user_id` | `BIGINT` | The user. Deleting the user deletes the session. |
  | `token_hash` | `VARCHAR(64)` | Unique, in the format of a SHA-256 hash |
  | `created_at` | `TIMESTAMPTZ` | Set by PostgreSQL |
  | `expires_at` | `TIMESTAMPTZ` | Later than `created_at` |

- **R16.** The token contains 32 random bytes. The database stores only its SHA-256 hash. A fast hash is enough here, because a random token cannot be guessed like a password.
- **R17.** A session ends 7 days after login and is not extended (D7). Expired sessions are never accepted. A user's expired sessions are deleted at their next login, without a background service.
- **R18.** The token is sent only in a cookie with `HttpOnly`, `SameSite=Lax` and a lifetime of 7 days. It never appears in a response body, a web address or a log.
- **R19.** The new setting `SESSION_COOKIE_SECURE` decides whether the cookie is sent only over HTTPS. It is `false` for local development and must be `true` in production. It has no default value, like the other settings.

### 3.5 API

- **R20.** The endpoints are:

  | Endpoint | Success | Expected errors |
  |---|---|---|
  | `POST /auth/register` | `201`, own account | `409` email already registered, `422` invalid input |
  | `POST /auth/login` | `200`, own account | `401` wrong login data, `422` invalid input |
  | `POST /auth/logout` | `204`, no content | – |
  | `GET /auth/me` | `200`, own account | `401` not logged in |

  R22 and R23 describe `403` and `503`, which are not listed in this table.

- **R21.** "Own account" contains only `id` and `email`.
- **R22.** Requests that can change data are refused with `403` if they contain an `Origin` header that is not listed in `CORS_ORIGINS`. Requests without this header are accepted for tests and non-browser clients. A missing header is **not** proof that a request is safe: such a request must still pass all other checks, such as login and input validation. Checking `Origin` and using `SameSite` cookies are two layers of protection against requests from other websites (CSRF). They do not guarantee protection against every kind of request.
- **R23.** If the database is unavailable, every request that needs it gets `503` without internal details. This applies to registration, login, and to logout and `/auth/me` with a session cookie. Without a session cookie, logout and `/auth/me` do not need the database and answer `204` and `401` as usual. Each use of a database connection has the same 4-second limit as the health check.
- **R24.** Responses with account data are not stored by the browser.
- **R25.** `GET /health` stays public and unchanged.

### 3.6 Authorization

- **R26.** One reusable function determines the current user from the session. `GET /auth/me` uses it.
- **R27.** The current user always comes from the session, never from an ID in the request.
- **R28.** Phase 4 must use this function for every subscription and category query. Its tests must prove that one user cannot access another user's records. This is recorded in the roadmap (D5).

### 3.7 Frontend

- **R29.** The pages are `/register`, `/login` and the protected start page `/` (D3). They use the `react-router` package (D4).
- **R30.** Anyone who is not logged in is sent from `/` to `/login`. Logged-in users who open `/login` or `/register` are sent to `/`.
- **R31.** While the login status is being checked, no private content is shown. If the backend is unavailable, the page says so and does not treat the user as logged out.
- **R32.** The start page shows the user's email and a logout button.
- **R33.** The existing message about the availability of the backend and database stays visible on all three pages.
- **R34.** The frontend never stores the password or token.
- **R35.** During development, Vite forwards requests that start with `/api` to `http://127.0.0.1:8000` and removes this prefix. `VITE_API_URL` is set to `/api`. The browser therefore sees only one website, which the cookie needs. Phase 9 must also provide the frontend and API under one website.

Protected pages only make the application easier to use. The actual protection is always in the backend.

### 3.8 Connection pool

- **R36.** The 0.5-second limit for waiting for a free connection stays (D10). No database connection is held while a password is hashed or checked, because this slow step would otherwise block connections for other requests.

### 3.9 Tests

- **R37.** Tests that use database tables run only in `subtrack_test`, with the existing protection. The other tests run without PostgreSQL. The development database `subtrack` is never downgraded.
- **R38.** The tests cover at least:

  | Topic | What is proven |
  |---|---|
  | Passwords | Limits at 14, 15, 128 and 129 characters, spaces kept, no password in errors or logs |
  | Stored hashes | Damaged hashes and the sample users' marker are rejected without a server error |
  | Registration | Success, invalid input, duplicate email, also with different capitals and at the same moment |
  | Login | Success and the same response for every kind of wrong login data |
  | Sessions | Only the hash is stored, expiry, deletion of expired sessions at login, cookie properties with both values of the setting |
  | Several sessions | A login or registration replaces only the session of the submitted cookie, and logout ends only the current session |
  | Failed replacement | If a login or registration fails, the session of the submitted cookie stays valid |
  | Two users | `/auth/me` returns only the account that belongs to the session, even if the request contains another ID |
  | Origin header | A listed or missing header is accepted. Any other value is refused and changes nothing. |
  | Connections | No connection is in use while a password is hashed or checked |
  | Unavailable database | `503` without internal details |
  | Migration `0002` | It can be applied, undone and applied again, keeps existing data, and matches the models |

- **R39.** All existing tests still pass. Tests that expect exactly six tables or revision `0001` are extended for the new table, but not weakened.
- **R40.** The frontend is checked with the TypeScript build and documented manual tests, including the three availability messages.

### 3.10 Documentation

- **R41.** The README explains the new setting, the update steps, the changed frontend address and how to create an account.
- **R42.** The roadmap is changed as follows, in the first documentation commit on the Phase 3 branch after the specification:

  | Phase | Change |
  |---|---|
  | 2 | ✅ Complete, in both places |
  | 3 | In progress, in both places. Simple registration and login pages are added to the planned work. |
  | 4 | The requirement from R28 is added |
  | 5 | "Implement registration and login pages" becomes "Complete the design of the registration and login pages" |
  | 9 | A login limit must be implemented and tested before public deployment. The cookie must be HTTPS-only, and the frontend and API must be reachable under one website. |

## 4. Approved decisions

Approved by the human developer on 2026-12-29.

| Decision | Approved choice | Reason |
|---|---|---|
| **D1. Staying logged in** | Sessions in the database | Logout works immediately, and no additional package is needed. |
| **D2. Password hashing** | Argon2id with `argon2-cffi` | A widely recommended algorithm, without writing our own security code. |
| **D3. Pages in this phase** | Simple working pages now, final design in Phase 5 | The roadmap requires protected frontend routes in Phase 3. |
| **D4. Page addresses** | `react-router` | Phase 5 needs several pages anyway. |
| **D5. Data separation** | Proven with `/auth/me` and two users now, and for subscriptions and categories in Phase 4 | Their endpoints are created in Phase 4. |
| **D6. Password rules** | 15 to 128 characters, no required character types | The password is the only protection of an account. Length protects better than required characters. |
| **D7. Session length** | 7 days, not extended | Simple and practical. |
| **D8. Login limit** | In Phase 9, before public deployment | Until then, the application runs only locally. |
| **D9. Registered email** | Reported clearly | Hiding it works well only with email verification. |
| **D10. Pool limit** | Stays at 0.5 seconds | There is no concrete technical reason to change it. |

`argon2-cffi` and `react-router` are the only new direct packages.

## 5. Known limitations

- Until Phase 9, nothing limits the number of login attempts.
- Registration reveals whether an email already has an account.
- Someone can register with an email that is not theirs, because it is not verified.
- A forgotten password cannot be reset.
- If a user deletes the cookie, the backend cannot recognize the old session. It ends after 7 days at the latest.
- If the connection is lost exactly while a registration or login is being saved, the page can show an error although everything was saved. The previous session of this browser has then ended, and the person can simply log in.
