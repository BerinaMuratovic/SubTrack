
# Phase 4 – Core Backend and Subscription Management: Validation

**Status:** Approved on 2027-01-01

Phase 4 is ready for review only when every check below passes.

## Notes

- All tests with tables use only `subtrack_test`. No check runs a migration on `subtrack` or deletes the Docker volume.
- `POSTGRES_PORT` must not be forwarded to another server while the database tests run.
- If a check fails or gives an unexpected result, work stops, and the result is reported. Tests are not changed or removed to make them pass.
- Passwords, tokens and connection addresses are never recorded in the results.

## V1 – Documentation order

- [ ] The specification is committed first, then the roadmap, then the first code.
- [ ] The roadmap contains exactly the changes from R47.

## V2 – Calculations

- [ ] All examples in R27 give exactly the listed dates.
- [ ] For every billing cycle, the result is correct with an anchor before today, today and after today.
- [ ] `n` is the smallest possible number: the result is today or later, and the previous renewal date is before today.
- [ ] The yearly and monthly amounts are correct for every billing cycle.
- [ ] Exactly half a cent is rounded up, and values just below it are rounded down.
- [ ] Several amounts are added exactly before the total is rounded.
- [ ] The example in R35 gives exactly the listed answer.
- [ ] No amount is calculated with a floating-point number.

## V3 – Input

- [ ] Names: 0 characters, only spaces, and one character too many are refused. The limits are accepted, and spaces at both ends are removed.
- [ ] Prices: `"0"` and `"99999999.99"` are accepted. Negative prices, three decimals, higher amounts, JSON numbers, `"1e2"` and `"NaN"` are refused.
- [ ] Every listed currency, billing cycle and status is accepted. Other values are refused.
- [ ] Dates: both limits are accepted. The days before and after them, impossible dates and other formats are refused.
- [ ] Notes: 2,000 characters are accepted and 2,001 refused. Empty notes become `null`.
- [ ] Control characters and incomplete Unicode characters are refused.
- [ ] Unknown fields, including `user_id` and `next_renewal_date`, are refused.
- [ ] An ID that is not a number, or is too large for the database, gives `422`.

## V4 – Categories

- [ ] Creating, listing, renaming and deleting work.
- [ ] A duplicate name gives `409`, also with other capitals and with two requests at the same moment.
- [ ] Two users can use the same name.
- [ ] Deleting a category keeps its subscriptions without a category.

## V5 – Subscriptions

- [ ] Creating, listing, reading, changing and deleting work, and the list has the required order.
- [ ] `PATCH` changes only the sent fields. `null` is accepted only for the three fields in R20.
- [ ] All changes between the three statuses work.
- [ ] An active subscription without a renewal date is refused when creating, when activating and when removing the date. Nothing is changed.
- [ ] Two simultaneous changes cannot create an active subscription without a renewal date.
- [ ] The stored anchor stays the same after reading and after changing other fields.
- [ ] Paused and cancelled subscriptions have `null` as `next_renewal_date`.
- [ ] Deleting a subscription also deletes its reminder connections and notifications, and nothing else.

## V6 – Spending

- [ ] Only active subscriptions of the current user count.
- [ ] Currencies are separate, and groups have the required content and order.
- [ ] Without active subscriptions, the answer contains `0` and empty lists.

## V7 – Access and errors

- [ ] Every endpoint of the application gives `401` without a valid session, except for the fixed list of public endpoints.
- [ ] For every endpoint of this phase, a user cannot see, change or delete another user's records.
- [ ] A record of another user and a missing record give exactly the same answer. The same applies to another user's category in a subscription.
- [ ] A request with a different `Origin` gives `403` and changes nothing.
- [ ] If the database is unavailable, the answer is `503` without internal details.
- [ ] Answers with user data contain the header `Cache-Control: no-store`.

## V8 – Manual tests

The human developer tests these points on the page `http://127.0.0.1:8000/docs`:

| Test | Expected result |
|---|---|
| Request `GET /subscriptions` without a login | `401` |
| Log in, and create a category | `201`, and the category appears in the list |
| Create the same category with other capitals | `409` |
| Create a monthly subscription with the anchor January 31 of an earlier year | `renewal_date` remains unchanged, and `next_renewal_date` is the first calculated renewal date that is today or later, following the original anchor. |
| Create a subscription with the price `"9.999"` | `422`, and nothing is created |
| Change only the price | All other fields stay the same |
| Pause the subscription, then read the spending | `next_renewal_date` is `null`, and the subscription does not count |
| Activate it again, then read the spending | The totals match a calculation by hand |
| Log in as the second user, and request the subscription by its ID | `404` |
| Log in as the first user again, and delete the category | The subscription still exists, without a category |

- [ ] All ten tests gave the expected result.

## V9 – Complete test suite and README

- [ ] All tests pass and none are skipped. No earlier test was removed or weakened.
- [ ] Without PostgreSQL, the other tests pass, and the database tests fail with a clear message.
- [ ] The test suite changes nothing in `subtrack`.
- [ ] The README matches the actual commands and files, and the human developer could follow it.

## V10 – Scope and final review

- [ ] Only Phase 4 files changed, and none contains a secret.
- [ ] No package, table, column or migration was added. The migrations have no difference to `main`.
- [ ] There are no pages, reminder endpoints or other features from later phases.
- [ ] The human developer has reviewed and understood the changes.

## Results

Completed during Group 8 with the actual results.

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
