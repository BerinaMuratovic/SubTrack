
# Phase 4 – Core Backend and Subscription Management: Implementation Plan

**Status:** Approved on 2027-01-01

This plan implements `requirements.md`. References such as R12 point to that file, and checks such as V3 refer to `validation.md`.

## How the groups are worked through

- Groups are completed in order, and each finished group is marked with ✅.
- Each group starts only after the human developer's approval. The approval of this plan does not include any group.
- Before a group changes code, Claude shows the code for review. After each group, Claude shows the test results and stops.
- The human developer handles all Git operations.
- The symbol ⏸ marks a point where work stops until the human developer has acted.

| Group | Content | Changes the development database `subtrack`? |
|---|---|---|
| 1 | Specification and roadmap | No |
| 2 | Calculation of renewal dates and spending | No |
| 3 | Categories | No |
| 4 | Subscriptions | No |
| 5 | Spending endpoint and access tests | No |
| 6 | Manual tests | **Yes**, the human developer creates test data |
| 7 | README | No |
| 8 | Final validation and handover | No |

No group adds a package or a migration.

## Structure

| File in `backend/app` | Responsibility |
|---|---|
| `services/renewals.py` (new) | Calculates the next renewal date from the anchor |
| `services/spending.py` (new) | Calculates spending, and reads the subscriptions needed for it |
| `services/categories.py` (new) | Rules and queries for categories |
| `services/subscriptions.py` (new) | Rules and queries for subscriptions |
| `routes/categories.py`, `routes/subscriptions.py`, `routes/spending.py` (new) | Handle requests and answers |
| `schemas.py` | Additional input rules and answers |
| `dependencies.py` | "Today" in UTC, and the header that forbids storing answers |
| `main.py` | Adds the new endpoints |
| `models.py` | Only a comment that `next_renewal_date` contains the anchor |

Services receive the engine and the user's ID, like the service for accounts in Phase 3. They use the existing `database_session`, so each change is saved completely or not at all.

## Group 1 – Specification and roadmap ✅

1. The human developer creates the branch `feature/phase-4-core-backend` from `main`.
2. Create `requirements.md`, `plan.md` and `validation.md` in `docs/specs/phase-04-core-backend/`. ⏸ The human developer reviews and commits them.
3. After a separate approval, update the roadmap as described in R47. ⏸ The human developer commits this separately.

**Checks:** V1

## Group 2 – Calculation of renewal dates and spending ✅

These functions need neither a database nor the current time. They receive all values, including "today".

1. Add `services/renewals.py`. The months are added to the anchor, and the day is limited to the last day of the resulting month:

   ```python
   def add_months(anchor: date, months: int) -> date:
       """Use the day of the anchor, or the last day of a shorter month."""
       years, month_index = divmod(anchor.month - 1 + months, 12)
       year, month = anchor.year + years, month_index + 1
       last_day = monthrange(year, month)[1]
       return date(year, month, min(anchor.day, last_day))
   ```

   `n` is calculated from the distance between the anchor and today, without trying every cycle.
2. Add the calculation to `services/spending.py`. The exact yearly amounts are added first. Each total is then rounded once with `ROUND_HALF_UP`.
3. Add tests for both, with fixed dates and amounts.

**Checks:** V2

## Group 3 – Categories ✅

1. Add the rules for names to `schemas.py`, and refuse unknown fields.
2. Add `services/categories.py` and `routes/categories.py` with the four endpoints.
3. **Duplicate names:** the unique rule of the database decides, also for two requests at the same moment. Its error becomes `409`.
4. Every query contains the user's ID. If it finds nothing, the answer is `404`, for another user's category as well as for a missing one.
5. Add tests without PostgreSQL for the input and answers, and tests in `subtrack_test` for the complete process.

**Checks:** V3, V4, V7

## Group 4 – Subscriptions ✅

1. Add the rules from R15 to R20 to `schemas.py`. Prices are checked as text before they become a `Decimal`. Dates are accepted only in the form `YYYY-MM-DD`.
2. Add `services/subscriptions.py` and `routes/subscriptions.py` with the five endpoints.
3. Add the comment about the anchor to `models.py`.
4. Add tests as in Group 3.

**Order of a change with `PATCH`, in one transaction**

1. Check without a lock that the subscription belongs to the user. If not, the answer is `404`, even if the category is also wrong.
2. If the request contains a category, check that it belongs to the user, and protect it from being deleted until the end of the transaction.
3. Read the user's subscription and lock it. Check again that it exists, because it may have been deleted since step 1.
4. Combine the stored and the new values, and check that an active subscription has a renewal date.
5. Save only the sent fields.

The lock prevents two simultaneous requests from creating an invalid combination, for example if one activates a subscription while the other removes its date. Locking the category first avoids a deadlock with a request that deletes this category. In a deadlock, two requests would wait for each other.

**Checks:** V3, V5, V7

## Group 5 – Spending endpoint and access tests ✅

1. Add the query to `services/spending.py`, and add `routes/spending.py`.
2. Add a test that goes through all endpoints of the application. Every endpoint must give `401` without a login, except for a short fixed list of public ones. A later endpoint without protection makes this test fail.
3. Add tests with two users for every endpoint of this phase, and for an unavailable database.
4. Run the complete test suite.

**Checks:** V6, V7

## Group 6 – Manual tests ✅

1. ⏸ The human developer changes `CORS_ORIGINS` in `.env` and restarts the backend, as described in R44.
2. ⏸ After approving the exact instructions, the human developer does the tests in V8.

The tests create two accounts, `phase4.first@example.com` and `phase4.test@example.com`, which stay in `subtrack`. The existing account `group7.test@example.com` is not used, because its password is no longer known. The subscriptions Netflix and Domain remain in the first account, and no category remains.

**Checks:** V8

## Group 7 – README ✅

Update the current status, the project structure and the section about the API documentation, including the optional setting from R44.

**Checks:** V9, the part for the README

## Group 8 – Final validation and handover ✅

1. Run all checks in `validation.md`. The manual tests are not repeated.
2. Record the results after the human developer's approval.
3. Provide the handover report required by `CLAUDE.md` and the text of the pull request.

**Checks:** V1 to V10

## Points to know

- **Calculated dates are not stored.** Lists are therefore sorted in Python after the dates have been calculated. This is fast enough for the number of subscriptions that one person has.
- **Database tests never run at the same time**, because they share `subtrack_test`.
- **Port of the database:** `POSTGRES_PORT` must not be forwarded to another server while the database tests run.
