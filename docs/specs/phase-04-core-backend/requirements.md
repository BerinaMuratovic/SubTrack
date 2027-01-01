
# Phase 4 – Core Backend and Subscription Management: Requirements

**Status:** Approved on 2027-01-01

**Roadmap phase:** Phase 4 – Core Backend and Subscription Management

## 1. Goal

Logged-in users can manage their own subscriptions and categories through the API, and the backend calculates their upcoming renewals and their spending. Phase 5 builds the pages on top of this.

## 2. Scope

### In scope

- Creating, reading, changing and deleting subscriptions and categories.
- Changing the status of a subscription.
- Calculating the next renewal date.
- Calculating monthly and yearly spending.
- Validating all input, and limiting every query to the current user.
- Tests, README and roadmap updates.

### Out of scope

| Topic | When |
|---|---|
| Pages, forms and dashboard | Phase 5 |
| Reminder preferences and sending reminders | Phase 6 |
| Time zone for reminders (Q11 of Phase 2) | Phase 6 |
| MCP tools | Phase 7 |
| Search, filters, splitting lists into pages, currency conversion, price history, starter categories | Not planned |

This phase adds no package, no table and no migration.

## 3. Requirements

References such as D1 point to the decisions in section 4.

### 3.1 Access and ownership

- **R1.** Every endpoint of this phase needs a valid login and determines the user with `get_current_user` from Phase 3. Without a valid session, the answer is `401`.
- **R2.** Every query for subscriptions and categories is limited to the current user. The user never comes from the request.
- **R3.** A record of another user gives the same `404` answer as a record that does not exist (D5).
- **R4.** A subscription can use only a category of the same user. Another user's category gives the same `422` answer as a category that does not exist.
- **R5.** The existing protections also apply: the check of the `Origin` header, `503` without internal details if the database is unavailable, and the 4-second limit for database work.
- **R6.** The browser does not store answers with user data.

### 3.2 API

- **R7.** The endpoints are:

  | Endpoint | Success | Expected errors |
  |---|---|---|
  | `GET /categories` | `200`, all own categories | – |
  | `POST /categories` | `201`, the new category | `409` name already exists, `422` |
  | `PATCH /categories/{id}` | `200`, the changed category | `404`, `409`, `422` |
  | `DELETE /categories/{id}` | `204`, no content | `404`, `422` |
  | `GET /subscriptions` | `200`, all own subscriptions | – |
  | `POST /subscriptions` | `201`, the new subscription | `422` |
  | `GET /subscriptions/{id}` | `200`, the subscription | `404`, `422` |
  | `PATCH /subscriptions/{id}` | `200`, the changed subscription | `404`, `422` |
  | `DELETE /subscriptions/{id}` | `204`, no content | `404`, `422` |
  | `GET /spending` | `200`, the spending summary | – |

  `401`, `403` and `503` are described in R1 and R5. `422` means invalid input, including an `{id}` that is not a valid number.

- **R8.** `PATCH` changes only the fields in the request. All other fields keep their values. A request without any field changes nothing and returns the record.
- **R9.** Unknown fields, such as `user_id` or `next_renewal_date`, are refused with `422` (D12).
- **R10.** Categories are sorted by name, ignoring capitals. Active subscriptions come first, sorted by their next renewal date, followed by the others. Subscriptions that are still equal are sorted by service name and then by ID.

### 3.3 Categories

- **R11.** A category in an answer contains `id` and `name`.
- **R12.** The name is required and has 1 to 50 characters. Spaces before and after it are removed.
- **R13.** Names are unique per user, ignoring capitals. This also applies if two requests arrive at the same moment. Users can change only the capitals of an existing name.
- **R14.** Deleting a category keeps its subscriptions without a category.

### 3.4 Subscriptions

- **R15.** The input fields are:

  | Field | When creating | Rule |
  |---|---|---|
  | `service_name` | Required | 1 to 100 characters. Spaces before and after it are removed. |
  | `category_id` | Optional | An own category, or `null` |
  | `price` | Required | Text from `"0"` to `"99999999.99"` with at most two decimals (D10) |
  | `currency` | Required | One of the currencies in R16, in capitals |
  | `billing_cycle` | Required | `weekly`, `monthly`, `quarterly` or `yearly` |
  | `renewal_date` | Required if active | From `2000-01-01` to `2100-12-31` (D13). A date in the past is allowed. |
  | `status` | Optional, `active` if missing | `active`, `paused` or `cancelled` |
  | `notes` | Optional | At most 2,000 characters. Notes that are empty or contain only spaces are saved as `null`. |

- **R16.** The allowed currencies are EUR, USD, GBP, CHF, BAM, RSD, SEK, NOK, DKK, PLN, CZK, HUF, CAD and AUD (D3).
- **R17.** A price with more than two decimals is refused and never rounded. Negative prices, JSON numbers and notations such as `"1e2"` are also refused.
- **R18.** Names cannot contain line breaks or other control characters. Notes can contain line breaks and tabs, but no other control characters. Incomplete Unicode characters are refused everywhere.
- **R19.** A subscription in an answer contains its `id`, all fields from R15, `next_renewal_date`, `created_at` and `updated_at`. The price always has two decimals. `user_id` is not returned.
- **R20.** In a `PATCH` request, `category_id`, `notes` and `renewal_date` can be set to `null` to empty them. The other fields cannot be `null`.

### 3.5 Status

- **R21.** Users can change the status freely between `active`, `paused` and `cancelled` (D4).
- **R22.** After every change, an active subscription must have a renewal date. Otherwise, the answer is `422`, and nothing is changed. The stored values and the new values are checked together.
- **R23.** Cancelling keeps the record. Deleting removes the subscription permanently, together with its reminder connections and notifications.

### 3.6 Renewal dates

- **R24.** The date that the user enters is the **anchor**. It is stored in the existing column `next_renewal_date` and is called `renewal_date` in the API. The backend never replaces it with a calculated date. Only the user can change it (D1, D9).
- **R25.** For an active subscription, the API field `next_renewal_date` contains the first renewal date that is today or later. If the anchor is today or in the future, this is the anchor itself. For paused and cancelled subscriptions, the field is `null`.
- **R26.** Every renewal date is calculated directly from the anchor and never from a previously calculated date. `n` is the number of billing cycles since the anchor. For `next_renewal_date`, `n` is the smallest non-negative integer for which the calculated renewal date is today or later. If the anchor is today or in the future, `n` is therefore `0`:

  | Billing cycle | Renewal date |
  |---|---|
  | `weekly` | Anchor + 7 × `n` days |
  | `monthly` | Anchor + `n` months |
  | `quarterly` | Anchor + 3 × `n` months |
  | `yearly` | Anchor + 12 × `n` months |

- **R27.** If the resulting month does not have the day of the anchor, its last day is used. Later months use the day of the anchor again:

  | Anchor | Billing cycle | Following renewal dates |
  |---|---|---|
  | `2027-01-31` | `monthly` | `2027-02-28`, `2027-03-31`, `2027-04-30`, `2027-05-31` |
  | `2028-01-31` | `monthly` | `2028-02-29`, `2028-03-31`, `2028-04-30`, `2028-05-31` |
  | `2027-11-30` | `quarterly` | `2028-02-29`, `2028-05-30`, `2028-08-30`, `2028-11-30` |
  | `2028-02-29` | `yearly` | `2029-02-28`, `2030-02-28`, `2031-02-28`, `2032-02-29` |

- **R28.** "Today" is the current date in UTC. It is determined once per request.

### 3.7 Spending

- **R29.** Only active subscriptions count. Their renewal date does not matter.
- **R30.** All calculations use Python's `Decimal` type. Floating-point numbers are never used for amounts.
- **R31.** The yearly amount of a subscription is its price multiplied by the number of billing cycles in a year:

  | Billing cycle | Factor |
  |---|---|
  | `weekly` | 52 |
  | `monthly` | 12 |
  | `quarterly` | 4 |
  | `yearly` | 1 |

- **R32.** For each total, the exact yearly amounts are added first. The monthly total is this exact sum divided by 12.
- **R33.** Each final total is rounded once to two decimals with the rule **half up** (`ROUND_HALF_UP`): from half a cent, it is rounded up. For example, `0.005` becomes `0.01`, and `3.333…` becomes `3.33`. No intermediate result is rounded (D11).
- **R34.** Totals are separate for each currency and are never converted or added together.
- **R35.** The answer contains the number of active subscriptions, the totals for each currency, and the totals for each category and currency. Subscriptions without a category form their own group with `null` as its category. For example, a user pays EUR 12.99 per month and EUR 3.00 per week in the category "Streaming", and BAM 10.00 per quarter without a category:

  ```json
  {
    "active_subscriptions": 3,
    "totals": [
      {"currency": "BAM", "monthly": "3.33", "yearly": "40.00"},
      {"currency": "EUR", "monthly": "25.99", "yearly": "311.88"}
    ],
    "categories": [
      {"category_id": 1, "category_name": "Streaming", "currency": "EUR", "monthly": "25.99", "yearly": "311.88"},
      {"category_id": null, "category_name": null, "currency": "BAM", "monthly": "3.33", "yearly": "40.00"}
    ]
  }
  ```

- **R36.** Totals are sorted by currency. Groups are sorted by category name, ignoring capitals, and then by currency. The group without a category comes last. Categories without active subscriptions are not listed.

### 3.8 Structure and errors

- **R37.** Routes only handle requests and answers. The rules, calculations and database queries are in services. The calculations of dates and spending need no database and receive "today" as a value, so that they can be tested with fixed dates.
- **R38.** Invalid input never causes a server error. If the database rejects a value or two requests conflict, the user gets one of the expected errors from R7.
- **R39.** If a change fails, nothing of it is saved.

### 3.9 Tests

- **R40.** Tests that use tables run only in `subtrack_test`, with the existing protection. All other tests run without PostgreSQL.
- **R41.** The tests cover at least:

  | Topic | What is proven |
  |---|---|
  | Two users | For each endpoint, one user cannot see, change or delete the other's records, or use the other's category. Lists and spending contain only own data. |
  | Login | Every endpoint gives `401` without a valid session |
  | Input | Every rule at its limits, unknown fields, and wrong types |
  | Changes | Only the sent fields change, and `null` is handled as in R20 |
  | Status | All changes between the three statuses, and R22 |
  | Anchor | All examples in R27, every billing cycle, and an anchor in the past, today and in the future. The stored anchor stays the same after reading and after changing other fields. |
  | Spending | Every billing cycle, several currencies, groups, no active subscriptions, paused and cancelled subscriptions, and rounding exactly at half a cent |
  | Categories | Duplicate names, also with other capitals and at the same moment, and deleting a category in use |
  | Unavailable database | `503` without internal details |

- **R42.** All 667 existing tests still pass and are not weakened.
- **R43.** The human developer tests the endpoints manually, as described in section 3.10.

### 3.10 Manual tests with the API documentation

- **R44.** The human developer uses the page `http://127.0.0.1:8000/docs` (D8). The backend currently refuses changes from this page with `403`, because its address is not in `CORS_ORIGINS`. The code of the `Origin` check is not changed. Only the local `.env` file is changed:

  1. Open `.env` in the `SubTrack` folder, not `.env.example`.
  2. Replace the line

     ```dotenv
     CORS_ORIGINS=["http://localhost:5173"]
     ```

     with

     ```dotenv
     CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:8000"]
     ```

  3. Save the file.
  4. Stop the backend with `Ctrl+C` in its terminal. Saving is not enough, because the backend reads `.env` only when it starts, and `--reload` does not notice changes in this file.
  5. Start it again from the `SubTrack` folder:

     ```powershell
     cd backend
     .\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --reload
     ```

  6. Open `http://127.0.0.1:8000/docs` and log in with `POST /auth/login`. The browser then sends the login cookie with the following requests.

- **R45.** The additional address is only for local development. `.env.example` is not changed, and the production settings in Phase 9 must not contain it.

### 3.11 Documentation

- **R46.** The README describes the new features and the optional setting from R44.
- **R47.** The roadmap is changed in the first documentation commit after the specification:

  | Phase | Change |
  |---|---|
  | 4 | In progress, in both places |
  | 6 | "Add endpoints and a page for reminder preferences" is added to the planned work |

## 4. Decisions

Approved by the human developer on 2027-01-01.

| Decision | Choice | Reason |
|---|---|---|
| **D1. Renewal dates** | Calculated from the stored anchor when needed | No background work, and the day of the month is not lost. This answers Q10 of Phase 2. |
| **D2. Spending** | Only active subscriptions, with decimal arithmetic, and rounded only at the end | The results are exact and easy to check. |
| **D3. Currencies** | A fixed list of 14 | It catches typing mistakes and is easy to extend. |
| **D4. Status** | Free changes with the normal `PATCH` | No additional endpoints are needed. |
| **D5. Other users' records** | `404`, as if they did not exist | The answer does not reveal that a record exists. |
| **D6. Starter categories** | None | Users create only what they need. |
| **D7. Reminder preferences** | Phase 6 | They are useful only together with reminders. |
| **D8. Manual tests** | API documentation page, with one additional address in the local `.env` | No change to the code or the protection is needed. |
| **D9. Names of the two dates** | `renewal_date` for the anchor and `next_renewal_date` for the calculated date | A client cannot overwrite the anchor with a calculated date by mistake. |
| **D10. Prices in JSON** | Text, such as `"12.99"`, in requests and answers | JSON numbers are often read as floating-point numbers, which cannot represent most decimals exactly. |
| **D11. Rounding** | Half up, once at the end | This is the rule that most people know from school. |
| **D12. Unknown fields** | Refused | Typing mistakes are noticed instead of being ignored. |
| **D13. Range of renewal dates** | 2000 to 2100 | It catches mistakes such as the year `0227`. |

## 5. Known limitations

- The database column `next_renewal_date` contains the anchor, although its name suggests the calculated date. Renaming it would need a migration. A comment in the model explains it.
- The backend always uses the day of the anchor that the user entered. If a user enters February 28 as the original anchor, all following monthly renewals are on the 28th, for example March 28 and April 28. This differs from the anchor January 31 in R27, where February 28 is only a calculated date and the following renewal is on March 31. A user whose subscription renews on the last day of every month should therefore enter a date with the day 31, such as January 31.
- Shortly after midnight, "today" in UTC can still be the previous day in the user's time zone.
- The backend assumes that renewals take place as planned. It does not know whether a payment was actually made.
- A year is calculated as 52 weeks, although it is slightly longer.
- Because each total is rounded separately, the monthly amounts of the groups can differ from the monthly total by a few cents. The yearly amounts always match.
