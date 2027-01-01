import { Link } from 'react-router'
import type { Subscription } from '../api/subscriptions.ts'
import { compareAmounts, formatAmount } from '../money.ts'

const MAX_EXPENSES = 5

/** The active subscriptions of one currency with the highest yearly cost. */
function LargestExpenses({ subscriptions }: { subscriptions: Subscription[] }) {
  const largest = subscriptions
    .toSorted(
      (first, second) =>
        compareAmounts(first.yearly_cost, second.yearly_cost) ||
        first.service_name.localeCompare(second.service_name),
    )
    .slice(0, MAX_EXPENSES)

  return (
    <ol className="list">
      {largest.map((subscription) => (
        <li key={subscription.id}>
          <Link to={`/subscriptions/${subscription.id}`}>{subscription.service_name}</Link>
          <div>
            {formatAmount(subscription.currency, subscription.yearly_cost)} per year
            <div className="hint">
              {formatAmount(subscription.currency, subscription.monthly_cost)} per month
            </div>
          </div>
        </li>
      ))}
    </ol>
  )
}

export default LargestExpenses
