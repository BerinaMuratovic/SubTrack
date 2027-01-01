# Phase 5 – Core Frontend and User Interface: Requirements

**Status:** Approved on 2027-01-01

**Roadmap phase:** Phase 5 – Core Frontend and User Interface

## 1. Goal

Logged-in users can manage their subscriptions and categories in the browser and see their spending and upcoming renewals. The pages use the API from Phase 4.

## 2. Scope

### In scope

- A dashboard, and pages for subscriptions, renewals and categories.
- The final design of all pages, including registration and login.
- Monthly and yearly cost of each subscription in the API.
- Loading, empty and error states.
- Backend tests, documented manual tests, README and roadmap updates.

### Out of scope

| Topic | When |
|---|---|
| Reminder preferences and sending reminders | Phase 6 |
| Public website | Phase 9 |
| Calendar grid, dark mode, search, filters, currency conversion, resetting a password, saving unfinished forms, automated frontend tests | Not planned |

This phase adds no package, no table and no migration.

## 3. Requirements

References such as D1 point to the decisions in section 4.

### 3.1 Cost of a subscription (backend)

- **R1.** Every subscription in an answer of the API also contains `monthly_cost` and `yearly_cost`. This applies to the list, reading, creating and changing.
- **R2.** The values follow the rules R30, R31 and R33 of Phase 4 and use only `Decimal`:

  - **Exact yearly cost:** the price multiplied by the number of billing cycles in a year (52, 12, 4 or 1).
  - **`yearly_cost`:** the exact yearly cost, rounded to two decimals.
  - **`monthly_cost`:** the exact yearly cost divided by 12, rounded to two decimals.

  The two values are rounded independently of each other with `ROUND_HALF_UP`, once at the end of each calculation. `monthly_cost` is never calculated from the rounded `yearly_cost`, and no intermediate result is rounded.

  | Price | Billing cycle | `monthly_cost` | `yearly_cost` |
  |---|---|---|---|
  | `10.00` | `weekly` | `43.33` | `520.00` |
  | `10.00` | `monthly` | `10.00` | `120.00` |
  | `10.00` | `quarterly` | `3.33` | `40.00` |
  | `10.00` | `yearly` | `0.83` | `10.00` |
  | `0.06` | `yearly` | `0.01` | `0.06` |

- **R3.** Both values are text with two decimals. They are calculated when needed and never stored.
- **R4.** The values are also returned for paused and cancelled subscriptions (D13). `GET /spending` still counts only active ones, and its results do not change.
- **R5.** The calculation exists only once, in `services/spending.py`. `GET /spending` uses the same rules.
- **R6.** Clients cannot send either field. Like other unknown fields, they are refused with `422`.

### 3.2 Pages

- **R7.** The pages are:

  | Address | Page | Login |
  |---|---|---|
  | `/login`, `/register` | Login and registration | Only without a login |
  | `/` | Dashboard | Needed |
  | `/subscriptions` | All subscriptions | Needed |
  | `/subscriptions/new` | Create a subscription | Needed |
  | `/subscriptions/:id` | Details | Needed |
  | `/subscriptions/:id/edit` | Edit a subscription | Needed |
  | `/renewals` | Upcoming renewals | Needed |
  | `/categories` | Categories | Needed |

- **R8.** Pages with a login show a navigation bar at the top with links to the dashboard, subscriptions, renewals and categories, the user's email and **Log out**. The current page is marked.
- **R9.** An unknown address leads to the dashboard, as before. A subscription that does not exist or belongs to another user gives the same message, with a link to the list.

### 3.3 Dashboard

- **R10.** The dashboard shows:

  | Part | Content |
  |---|---|
  | Summary | Number of active subscriptions, and the monthly and yearly total for each currency |
  | Upcoming renewals | Active subscriptions with a `next_renewal_date` from today to 30 days from today, with date, name and price |
  | Spending by category | Horizontal bars for each currency, with the monthly amount |
  | Largest expenses | Up to five active subscriptions for each currency, with yearly and monthly cost |

- **R11.** Largest expenses are sorted by `yearly_cost`, the highest first, and then by name. Each currency has its own list. Amounts in different currencies are never compared, added or converted.
- **R12.** Each currency has its own group of bars. The longest bar belongs to the largest monthly amount in this currency. If this amount is `0.00`, the bars are empty. Subscriptions without a category appear as "No category".
- **R13.** The frontend never uses floating-point arithmetic for amounts (D19), and never converts an amount to a floating-point number:

  - **Displayed amounts** always come from the backend. The frontend never calculates, adds or rounds them.
  - **Whole cents:** amounts from the backend always have exactly two decimals. The decimal point is removed from the text before `BigInt` is called, because `BigInt("12.99")` is invalid. For example, `"12.99"` becomes `"1299"` and then `1299n`.
  - **Sorting:** the whole cents are compared exactly as `BigInt`.
  - **Length of the bars:** `cents * 1000n / largest` is an integer division, so the share is rounded down to 0.1 percentage points. The result is a whole number from 0 to 1000. Only this share is then converted to a `Number` for the CSS width. It is never displayed.

### 3.4 Subscriptions

- **R14.** The list shows the name, category, price, billing cycle, status and next renewal. It keeps the order of the API: the next renewal first, then paused and cancelled subscriptions.
- **R15.** The details page shows all fields, including both costs, the entered renewal date, the next renewal and the notes with their line breaks. For paused and cancelled subscriptions, it explains that the costs currently do not count.
- **R16.** Creating and editing use the same form with the fields name, category, price, currency, billing cycle, renewal date and notes. A new subscription is always `active` and therefore needs a renewal date. The date can be empty only for paused and cancelled subscriptions. The form does not contain the status (D14).
- **R17.** When editing, the form explains that the renewal date is the original date from which later renewals are calculated. Only changed fields are sent.
- **R18.** The price can contain a comma or a point as the decimal separator, so `12,99` and `12.99` are the same. The form changes one comma into a point and does not round. Separators for thousands are not supported.
- **R19.** The details page changes the status:

  | Current status | Buttons |
  |---|---|
  | `active` | **Pause**, **Cancel subscription** |
  | `paused` | **Activate**, **Cancel subscription** |
  | `cancelled` | **Activate** |

  If a paused or cancelled subscription has no renewal date, **Activate** sends no request. Instead, it opens the edit form with the message "Enter a renewal date first. Then you can activate the subscription." Saving the form does not change the status. The user then returns to the details page and selects **Activate** again.

  The backend still checks this rule. If the date was removed in another tab in the meantime, its message is shown.

- **R20.** **Cancelling** changes the status to `cancelled` and keeps the record. **Deleting** removes the record permanently. Both need a confirmation (D15):

  | Action | Text | Buttons |
  |---|---|---|
  | Cancel | "Netflix stays in SubTrack with the status cancelled. It no longer counts as spending and has no upcoming renewals. You can activate it again later. This does not cancel your contract with the provider." | **Cancel subscription**, **Go back** |
  | Delete | "Netflix is deleted permanently, including its notes and reminder data. This cannot be undone. To keep the record, cancel the subscription instead." | **Delete permanently**, **Go back** |

- **R21.** Pausing and activating need no confirmation, because they can be undone immediately.

### 3.5 Renewals

- **R22.** The page shows the `next_renewal_date` of every active subscription, grouped by month, for example "January 2027". Each entry has the date, name and price. Paused and cancelled subscriptions are not shown.
- **R23.** The frontend never calculates a renewal date. Each subscription appears once, with its next renewal, even if it renews every week. The page explains this.

### 3.6 Categories

- **R24.** Users can create, rename and delete categories on one page.
- **R25.** Deleting needs a confirmation. It explains that the subscriptions are kept without a category.
- **R26.** If a name already exists, the message of the backend is shown, and the entered name is kept.

### 3.7 Display

- **R27.** The pages are in English. Dates are shown as "31 Jan 2027". The date from the API is not converted to another time zone, so the day never changes.
- **R28.** Amounts are shown with the currency first and a point, for example "EUR 12.99". There are no separators for thousands (D16).
- **R29.** "Today" in R10 is the current date in UTC, as in the backend.
- **R30.** The design uses plain CSS: light, with a dark teal accent, white cards and navigation at the top. It works from a width of 360 pixels without scrolling sideways.
- **R31.** All functions can be used with the keyboard. Every field has a label, the focus is visible, and text has sufficient contrast. The status is always written as text and not only shown by colour.

### 3.8 Loading, errors and login

- **R32.** Every page with data shows that it is loading, and a helpful message if there is no data, for example with a link to create the first subscription.
- **R33.** If loading fails, the page shows a message and a **Try again** button.
- **R34.** If saving fails, the message is shown, and everything entered is kept. R36 describes the only exception. For invalid input, the message names the field. The backend decides whether input is valid.
- **R35.** Buttons are disabled while a request is being sent, so that a double click does not send it twice.
- **R36.** If the backend answers with `401` while a page is used, the login has expired:

  1. A message appears over the page: "Your login has expired. Log in again. Entries that were not saved are lost."
  2. It stays until the user selects **Go to login**. Nothing is redirected before that.
  3. The login page opens. After the login, the dashboard opens (D17).

  Entered data is not saved automatically. A wrong password during login is not an expired login and still shows its own message. Opening SubTrack without a login leads directly to the login page, as before.

- **R37.** The connection message appears only if the backend or the database is unavailable (D10).
- **R38.** After every change, the pages show the current data.
- **R39.** The protection is still in the backend. Text entered by users is always shown as text and never as HTML.

### 3.9 Tests

- **R40.** Backend tests prove R1 to R6: all four billing cycles, rounding exactly at half a cent and just below it, `monthly_cost` calculated from the exact yearly cost, all three statuses, and the refusal of both fields in requests.
- **R41.** All 1,026 existing tests still pass. Tests that compare a complete subscription answer are extended by the two new fields and are not weakened.
- **R42.** The frontend is checked with the TypeScript build and documented manual tests (D6).
- **R43.** The manual tests cover at least: every page, creating with a comma and with a point, editing, all status changes, activating without a renewal date, both confirmations, several currencies, the order of the largest expenses, categories, empty pages, errors, an expired login, an unavailable backend, a narrow window and the keyboard.

### 3.10 Structure and documentation

- **R44.** Requests to the backend are only in `src/api/`. Pages are in `src/pages/`, and shared parts in `src/components/`. Data is loaded with React's own tools, as in Phase 3 (D7).
- **R45.** The README describes the new pages and the two new API fields.
- **R46.** In `docs/roadmap.md`, only the two status entries of Phase 5 change:

  | When | "Status" at the end of the section "Phase 5" | Row "5. Core Frontend" under "Overall Progress" |
  |---|---|---|
  | Until the implementation begins | Not started | Not started |
  | At the beginning of the implementation | In progress | In progress |
  | After the pull request has been merged | ✅ Complete | ✅ Complete |

  The implementation begins when the requirements, plan and validation are approved, the branch of this phase exists, and the specification is committed on it. The change to "In progress" is then the next commit, directly before the first code. Both changes need the human developer's approval. No other entry of the roadmap changes.

## 4. Decisions

Approved by the human developer on 2027-01-01. D19 and the message in D11 describe how the requested clarifications are implemented and are approved together with this document.

| Decision | Choice | Reason |
|---|---|---|
| **D1. Pages** | Dashboard, subscriptions, details, form, renewals by month, and categories | A list is easier to read on a phone than a calendar grid. |
| **D2. Cost of a subscription** | Calculated in the backend | The calculation stays exact and in one place. |
| **D3. Styling** | Plain CSS | No new package, and every line can be explained. |
| **D4. Design** | Calm and light, dark teal, white cards, top navigation, responsive, no dark mode | It is simple and easy to read. |
| **D5. Spending by category** | Horizontal CSS bars for each currency | A chart library is not needed for one chart. |
| **D6. Frontend tests** | TypeScript build and written manual tests | The constitution requires automated tests only for the backend. |
| **D7. Loading data** | React's own tools | This is the approach of Phase 3. |
| **D8. Decimal separator** | Comma and point | Both are common. |
| **D9. Deleting** | Always with a confirmation | It cannot be undone. |
| **D10. Connection message** | Only if something is wrong | It otherwise distracts. |
| **D11. Expired login** | A message that the user confirms, then the login page | The user understands what happened before the page changes. |
| **D12. Language** | English, dates such as "31 Jan 2027" | Such dates cannot be misunderstood. |
| **D13. Cost of inactive subscriptions** | Also calculated | Users see what activating would cost. |
| **D14. Status** | Changed only with buttons on the details page | The form cannot bypass the confirmation for cancelling. |
| **D15. Confirmations** | The `<dialog>` element of the browser | It supports the keyboard and needs no package. |
| **D16. Large amounts** | No separators for thousands | A comma could be mistaken for the decimal separator. |
| **D17. After an expired login** | The dashboard opens | This is simpler than returning to the previous page. |
| **D18. Largest expenses** | Up to five for each currency | The dashboard stays clear. |
| **D19. Amounts in the frontend** | Whole cents as `BigInt`, only for sorting and bar lengths | It is exact and part of JavaScript, so no package is needed. |

## 5. Known limitations

- Each subscription appears only once on the renewals page, even if it renews several times in a month.
- "Today" is the date in UTC. Shortly after midnight, it can still be the previous day for the user.
- If the login expires while a form is open, entries that were not saved are lost. They are not stored automatically.
- A change made in another browser tab appears only after the page is loaded again.
- Without automated frontend tests, a later change could break a page unnoticed. The manual tests reduce this risk.
- Because each cost is rounded separately, the monthly costs can differ from the monthly total by a few cents.
