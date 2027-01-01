import { Link, useParams } from 'react-router'
import { fetchCategories, findCategoryName } from '../api/categories.ts'
import { fetchSubscription } from '../api/subscriptions.ts'
import DataView from '../components/DataView.tsx'
import SubscriptionActions from '../components/SubscriptionActions.tsx'
import { formatDate } from '../dates.ts'
import { formatAmount } from '../money.ts'
import { useData } from '../useData.ts'

/** All details of one subscription. */
function SubscriptionPage() {
  const { id = '' } = useParams()
  const { result, reload } = useData(() =>
    Promise.all([fetchSubscription(id), fetchCategories()]),
  )

  return (
    <>
      <p>
        <Link to="/subscriptions">All subscriptions</Link>
      </p>
      <DataView result={result} reload={reload}>
        {([subscription, categories]) => (
          <>
            <h1>{subscription.service_name}</h1>
            <div className="card">
              {subscription.status !== 'active' && (
                <p>
                  This subscription is {subscription.status}. Its costs currently do not count as
                  spending.
                </p>
              )}
              <dl>
                <dt>Status</dt>
                <dd>
                  <span className={`status ${subscription.status}`}>{subscription.status}</span>
                </dd>
                <dt>Category</dt>
                <dd>{findCategoryName(categories, subscription.category_id)}</dd>
                <dt>Price</dt>
                <dd>
                  {formatAmount(subscription.currency, subscription.price)}{' '}
                  {subscription.billing_cycle}
                </dd>
                <dt>Cost per month</dt>
                <dd>{formatAmount(subscription.currency, subscription.monthly_cost)}</dd>
                <dt>Cost per year</dt>
                <dd>{formatAmount(subscription.currency, subscription.yearly_cost)}</dd>
                <dt>Next renewal</dt>
                <dd>{showDate(subscription.next_renewal_date)}</dd>
                <dt>Entered renewal date</dt>
                <dd>{showDate(subscription.renewal_date)}</dd>
                <dt>Notes</dt>
                <dd className="notes">{subscription.notes ?? 'None'}</dd>
                <dt>Created</dt>
                <dd>{showDate(subscription.created_at)}</dd>
                <dt>Last changed</dt>
                <dd>{showDate(subscription.updated_at)}</dd>
              </dl>
              <SubscriptionActions subscription={subscription} reload={reload} />
            </div>
          </>
        )}
      </DataView>
    </>
  )
}

/** A time also starts with its date, in UTC. */
function showDate(date: string | null): string {
  return date === null ? 'None' : formatDate(date.slice(0, 10))
}

export default SubscriptionPage
