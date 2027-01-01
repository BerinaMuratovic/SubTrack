# Phase 5 – Core Frontend and User Interface: Validation

**Status:** Approved on 2027-01-01

Phase 5 is ready for review only when every check below passes.

## Notes

- All tests with tables use only `subtrack_test`. No check runs a migration on `subtrack` or deletes the Docker volume.
- `POSTGRES_PORT` must not be forwarded to another server while the database tests run.
- If a check fails or gives an unexpected result, work stops, and the result is reported. Tests are not changed or removed to make them pass.
- Passwords, tokens and connection addresses are never recorded in the results.

## V1 – Documentation order

- [ ] The specification is committed first, then the roadmap, then the first code.
- [ ] Only the two status entries of Phase 5 changed in the roadmap (R46).

## V2 – Cost of a subscription

- [ ] All examples in R2 give exactly the listed values.
- [ ] Exactly half a cent is rounded up, and values just below it are rounded down.
- [ ] `monthly_cost` is calculated from the exact yearly cost, and both values are rounded independently and only once.
- [ ] Only `Decimal` is used, and the highest possible price stays exact.
- [ ] The results of `GET /spending` have not changed.

## V3 – API

- [ ] The list, reading, creating and changing return both costs as text with two decimals.
- [ ] Both costs are correct for active, paused and cancelled subscriptions, and change with the price and billing cycle.
- [ ] `monthly_cost` and `yearly_cost` in a request are refused with `422` when creating and changing.
- [ ] Every endpoint still needs a login, except for the fixed list of public endpoints.

## V4 – Build and code of the frontend

- [ ] `npm.cmd run build` succeeds without errors.
- [ ] `package.json` and `package-lock.json` have no difference to `main`.
- [ ] Requests are sent only from `src/api/`.
- [ ] No amount is converted with `Number`, `parseFloat` or `+`, and no displayed amount is calculated. The only `Number` in `money.ts` converts the share from 0 to 1000.
- [ ] No renewal date is calculated in the frontend.
- [ ] Text entered by users is never inserted as HTML.

## V5 – Amounts and dates in the frontend

Claude runs the finished functions of `money.ts` and `dates.ts` once with fixed values, using a temporary script outside the project. This uses only Node.js and adds no package and no test file.

- [ ] `"12.99"`, `"0.05"`, `"0.00"` and `"5199999999.48"` become `1299n`, `5n`, `0n` and `519999999948n`. The last one is the highest possible yearly cost of one subscription: `99999999.99` per week.
- [ ] Amounts are sorted by value and not as text: `100.00` comes before `99.99`, and `99.99` before `9.00`.
- [ ] Shares are rounded down: 1.00 of 3.00 gives `333`, and 2.00 of 3.00 gives `666`. The largest amount gives `1000`. If all amounts are `0.00`, the share is `0`.
- [ ] `2027-01-31` is shown as "31 Jan 2027" in time zones before and after UTC.
- [ ] The dashboard includes renewals today and in exactly 30 days, but not in 31 days.

## V6 – Manual tests

The human developer tests these points at `http://localhost:5173`, with the new account `phase5.test@example.com`:

| No. | Test | Expected result |
|---|---|---|
| 1 | Open SubTrack without a login | The login page opens, without a message about an expired login |
| 2 | Log in with a wrong password | The message for wrong login data appears |
| 3 | Register, and open all pages | Every page has a helpful message instead of an empty area |
| 4 | Create and rename a category, then use an existing name | Both changes appear. The duplicate is refused, and the entered name is kept. |
| 5 | Create one subscription with `12,99` and one with `12.99` | Both show the price 12.99 |
| 6 | Enter the price `9.999`, then leave the name empty | Each message names the field, and everything entered is kept |
| 7 | Read the details of a subscription for each billing cycle | Both costs match a calculation by hand |
| 8 | Change only the price | All other fields stay the same, and the costs change |
| 9 | Pause a subscription | It has no next renewal and does not count on the dashboard |
| 10 | Select **Cancel subscription**, then **Go back**, then confirm | Going back changes nothing. After confirming, the record remains with the status `cancelled`. |
| 11 | Activate it again | It is active and counts again |
| 12 | Remove the renewal date of a paused subscription, then select **Activate** | No request is sent, and the form opens with the message. After entering a date, activating works. |
| 13 | Use two currencies, and read the dashboard | Totals, bars and largest expenses are separate for each currency and match a calculation by hand. EUR 3.00 per week comes before EUR 100.00 per year. |
| 14 | Read the renewals page | Active subscriptions are grouped by month with the same dates as on their details pages |
| 15 | Select **Delete**, then **Go back**, then confirm | Going back changes nothing. After confirming, the subscription is gone. |
| 16 | Delete a category in use | The text explains the result, and the subscription remains without a category |
| 17 | Open the address of another user's subscription, then of one that does not exist | The message is the same |
| 18 | Open a form, log out in a second tab, then save the form | The message about the expired login stays until **Go to login** is selected. After the login, the dashboard opens. |
| 19 | Stop the backend, and load a page. Start it again, and select **Try again** | The messages explain the problem, and the page then works |
| 20 | Stop the database, and load a page. Start it again. | The message says that the database is unavailable, and the page then works |
| 21 | Use a width of 360 pixels | All pages can be used without scrolling sideways |
| 22 | Create and delete a subscription using only the keyboard | Everything can be reached, and the focus is always visible |

- [ ] All 22 tests gave the expected result.
- [ ] The data of all earlier accounts in `subtrack` is unchanged.

## V7 – Complete test suite and README

- [ ] All tests pass and none are skipped. No earlier test was removed or weakened.
- [ ] Without PostgreSQL, the other tests pass, and the database tests fail with a clear message.
- [ ] The test suite changes nothing in `subtrack`.
- [ ] The README matches the actual commands, pages and files, and the human developer could follow it.

## V8 – Scope and final review

- [ ] Only Phase 5 files changed, and none contains a secret.
- [ ] No package, table, column or migration was added.
- [ ] There are no reminder preferences or other features from later phases.
- [ ] The human developer has reviewed and understood the changes.

## Results

Completed during Group 9 with the actual results.

| Check | Result | Date | Notes |
|---|---|---|---|
| V1 | Passed | 2027-01-01 | The order is specification, roadmap, first code. Only the two status entries of Phase 5 changed in the roadmap. |
| V2 | Passed | 2027-01-01 | Its tests passed in the complete suite. No floating-point numbers were found in the calculation code. |
| V3 | Passed | 2027-01-01 | Its tests passed in the complete suite. |
| V4 | Passed | 2027-01-01 | The build succeeded. `Number` is also used for parts of dates and for the ID of a category, but never for an amount. |
| V5 | Passed | 2027-01-01 | Checked in four time zones, before and after UTC. |
| V6 | Passed with deviations | 2027-01-01 | The human developer reported the expected result for all 22 tests. The second point, unchanged data of all earlier accounts, was **not met as written**. See "Deviations in the manual tests". |
| V7 | Passed | 2027-01-01 | 1,040 passed, 0 failed, 0 skipped. Without PostgreSQL, 725 passed, and the 315 database tests stopped with a clear message. `subtrack` stayed unchanged. The human developer could follow the README. |
| V8 | Passed | 2027-01-01 | 50 changed files, all belonging to Phase 5. No secrets, packages, migrations or features from later phases found. The human developer confirmed the review. |

### Deviations in the manual tests

- **Account:** most tests were done in `phase4.first@example.com` instead of the new account. The pages work the same way for every account.
- **Address:** because of a typing error, the new account is `phase5.test@example.co` instead of `phase5.test@example.com`.
- **Earlier accounts:** the data of `phase4.first@example.com` was therefore changed through the pages, already during the browser checks of Groups 5 and 6. Its subscriptions Netflix and Domain from Phase 4 were deleted. The sample data and all other earlier accounts are unchanged.
- **Several runs:** after the first run, the database showed that some tests had not been done yet. They were done afterwards, tests 19 and 20 last.
- **Evidence:** the database confirms only tests that change data. The start times confirm that the backend and the database were restarted for tests 19 and 20. Everything that was only visible on the screen relies on the report of the human developer.

### State of `subtrack` in Group 9

| Table | Rows | Compared with the state before Group 3 |
|---|---|---|
| `users` | 6 | The five earlier users are unchanged. The manual tests added `phase5.test@example.co`, which has no data. |
| `categories` | 6 | The four sample categories are unchanged. `phase4.first@example.com` now has two. |
| `subscriptions` | 13 | The six sample subscriptions are unchanged. `phase4.first@example.com` now has seven others instead of Netflix and Domain. |
| `reminder_rules` | 3 | Unchanged |
| `subscription_reminder_rules` | 5 | Unchanged |
| `reminder_notifications` | 4 | Unchanged |
| `sessions` | 1 | One open login of `phase4.first@example.com` |

The rows, fingerprints and structure were identical before and after the test runs. The revision is `0002`.

### Approvals and confirmations in Group 9

An approval only allowed a step to run. It does not say that the step passed.

| Approved by the human developer on 2027-01-01 | Scope |
|---|---|
| Final checks | Repository checks, read-only checks of `subtrack`, the frontend build, and both test runs, including emptying `subtrack_test` |
| Results | Recording these results and marking Group 9 in `plan.md` |

These approvals do not include pushing the branch, creating or merging the pull request, or marking Phase 5 as complete in the roadmap.

The human developer also confirmed that:

- They read the README and could follow it.
- They have reviewed the Phase 5 changes and understand them.

### Notes and limitations

- The tests ran in parts: first the tests without a database in two parallel parts, then all database tests one after another. Together, the parts contain every test.
- For the run without PostgreSQL, the tests were pointed to a closed port. The database itself kept running.
- All runs used the additional option `-p no:cacheprovider`, so that pytest saves no cache files. It does not change which tests run.
- No test was removed or weakened. Comparisons of complete subscription answers now also contain the two cost fields.
- Before each of Groups 3 to 6 was implemented, Claude also tested its pages in a browser with a simulated backend. These temporary tests are not part of the project.
- The search for secrets found only a message about the length of passwords. Claude did not compare the changes with the real password, because it does not read `.env`.
