# Phase 5 – Core Frontend and User Interface: Implementation Plan

**Status:** Approved on 2027-01-01

This plan implements `requirements.md`. References such as R12 point to that file, and checks such as V3 refer to `validation.md`.

## How the groups are worked through

- Groups are completed in order, and each finished group is marked with ✅.
- Each group starts only after the human developer's approval. The approval of this plan does not include any group.
- Before a group changes code, Claude shows the code for review. After each group, Claude shows the results of the checks and stops.
- After Groups 3 to 6, the human developer looks at the new pages in the browser before the group is marked.
- The human developer handles all Git operations.
- The symbol ⏸ marks a point where work stops until the human developer has acted.

| Group | Content | Changes the development database `subtrack`? |
|---|---|---|
| 1 | Specification and roadmap | No |
| 2 | Cost of a subscription in the backend | No |
| 3 | Foundation and design of the frontend | Only if the human developer registers an account |
| 4 | Categories | **Yes**, the human developer creates test data |
| 5 | Subscriptions | **Yes**, the human developer creates test data |
| 6 | Renewals and dashboard | **Yes**, the human developer creates test data |
| 7 | Manual tests | **Yes**, the human developer creates test data |
| 8 | README | No |
| 9 | Final validation and handover | No |

No group adds a package or a migration.

## Structure

**Backend, in `backend/app`**

| File | Change |
|---|---|
| `services/spending.py` | Calculates the cost of one subscription, and uses the same rules for the totals |
| `services/subscriptions.py` | Adds both costs to every subscription |
| `schemas.py` | Adds both fields to the answer |

**Frontend, in `frontend/src`**

| File | Responsibility |
|---|---|
| `api/request.ts` (new) | Sends every request, and reads errors. Parts of it move here from `api/auth.ts`. |
| `api/categories.ts`, `api/subscriptions.ts`, `api/spending.ts` (new) | The requests for each topic, with the types of the answers |
| `money.ts` (new) | Whole cents, sorting, and length of the bars (R13) |
| `dates.ts` (new) | Shows dates and months, and the 30 days of the dashboard (R27, R29) |
| `useData.ts` (new) | Loads data for a page, with the states loading, error and ready |
| `auth.tsx` | Also knows when a login has expired |
| `components/` | Navigation, confirmation, message for an expired login, loading and error states, and the form for subscriptions |
| `pages/` | One file for each page |
| `index.css` | The complete design |

`StartPage.tsx` is replaced by the dashboard.

## Group 1 – Specification and roadmap ✅

1. ⏸ The human developer creates the branch `feature/phase-5-core-frontend` from the current `main`.
2. Create `requirements.md`, `plan.md` and `validation.md` in `docs/specs/phase-05-core-frontend/`. ⏸ The human developer reviews and commits them.
3. After a separate approval, change the two entries of the roadmap to "In progress" as described in R46. ⏸ The human developer commits this separately, before the first code.

**Checks:** V1

## Group 2 – Cost of a subscription in the backend ✅

1. Add a function to `services/spending.py` that calculates the exact yearly cost of one price, and use it in the existing calculation of the totals as well.
2. Add `monthly_cost` and `yearly_cost` to the data of a subscription and to the answer.
3. Add tests without a database for R2 and R3, and tests in `subtrack_test` for the complete process.
4. Extend the existing tests that compare complete answers:

   | File | Reason |
   |---|---|
   | `tests/test_subscription_routes.py` | The example subscription and its expected answer need both fields. |
   | `tests/database/test_subscription_requests.py` | Two tests compare complete answers. After changing the price or billing cycle, the costs must also change. |

   No comparison is removed or made less strict. Every change is shown before it is made.
5. Run the complete test suite.

**Checks:** V2, V3

## Group 3 – Foundation and design of the frontend ✅

1. Move the shared code for requests to `api/request.ts`. Login and registration must work as before.
2. Add `money.ts` and `dates.ts`.
3. Add `useData.ts`, the confirmation with `<dialog>`, and the loading and error states.
4. **Expired login:** if any request other than login and the first check is answered with `401`, the message from R36 appears. Only **Go to login** ends the login status in the frontend. `LoginGuard` then opens the login page.
5. Add the navigation and the design, and finish the login and registration pages. Each later group adds its own link, so that no link leads to a missing page.
6. Show the connection message only if something is wrong.

**Checks:** V4, V5

## Group 4 – Categories ✅

1. Add `api/categories.ts` and the page for creating, renaming and deleting.
2. Add the link to the navigation.

This page comes first because it is small and already uses everything from Group 3.

**Checks:** V4

## Group 5 – Subscriptions ✅

1. Add `api/subscriptions.ts` and the list.
2. Add the details page with the buttons for the status, and both confirmations from R20.
3. Add the form for creating and editing. The comma in the price is changed into a point, and only changed fields are sent.
4. **Activating without a date:** the details page checks `renewal_date` first. If it is missing, no request is sent, and the edit form opens with the message from R19.

**Checks:** V4

## Group 6 – Renewals and dashboard ✅

1. Add the renewals page, grouped by the month of `next_renewal_date`.
2. Add `api/spending.ts` and the dashboard with its four parts.
3. Use `money.ts` for the order of the largest expenses and the length of the bars.
4. Remove `StartPage.tsx`.

**Checks:** V4, V5

## Group 7 – Manual tests ✅

1. Claude prepares exact instructions for the tests in V6, including the data to enter and the expected amounts.
2. ⏸ After approving the instructions, the human developer does the tests.
3. Claude compares `subtrack` with the expected state, by reading only.

The tests create the account `phase5.test@example.com`, which stays in `subtrack`. The data of all earlier accounts is not changed.

**Checks:** V6

## Group 8 – README ✅

Update the current status, the project structure, the description of the connection messages and the section "Try the API". Describe the new pages.

**Checks:** V7, the part for the README

## Group 9 – Final validation and handover ✅

1. Run all checks in `validation.md`. The manual tests are not repeated.
2. Record the results after the human developer's approval. ⏸ The human developer commits them **before** pushing the branch.
3. Provide the handover report required by `CLAUDE.md` and the text of the pull request.

**Checks:** V1 to V8

## Points to know

- **Errors in the browser** are not found by the backend tests. The browser checks after Groups 3 to 6 are therefore important.
- **Very small amounts** can have an empty bar, because the share is rounded down. The amount next to it is still correct.
- **Database tests never run at the same time**, because they share `subtrack_test`.
- **Port of the database:** `POSTGRES_PORT` must not be forwarded to another server while the database tests run.
