import { Link } from 'react-router'
import { fetchCategories, findCategoryName } from '../api/categories.ts'
import { fetchSubscriptions } from '../api/subscriptions.ts'
import DataView from '../components/DataView.tsx'
import { formatDate } from '../dates.ts'
import { formatAmount } from '../money.ts'
import { useData } from '../useData.ts'

/** Load both at the same time, because a subscription contains only the category's ID. */
function load() {
  return Promise.all([fetchSubscriptions(), fetchCategories()])
}

function SubscriptionsPage() {
  const { result, reload } = useData(load)

  return (
    <>
      <div className="title">
        <h1>Subscriptions</h1>
        <Link className="button" to="/subscriptions/new">
          New subscription
        </Link>
      </div>
      <DataView result={result} reload={reload}>
        {([subscriptions, categories]) =>
          subscriptions.length === 0 ? (
            <div className="card">
              <p>You have no subscriptions yet.</p>
              <p>
                <Link to="/subscriptions/new">Create your first subscription</Link>
              </p>
            </div>
          ) : (
            <ul className="card list">
              {subscriptions.map((subscription) => (
                <li key={subscription.id}>
                  <div className="main">
                    <Link to={`/subscriptions/${subscription.id}`}>
                      {subscription.service_name}
                    </Link>{' '}
                    <span className={`status ${subscription.status}`}>{subscription.status}</span>
                    <div className="hint">
                      {findCategoryName(categories, subscription.category_id)}
                    </div>
                  </div>
                  <div className="side">
                    {formatAmount(subscription.currency, subscription.price)}{' '}
                    {subscription.billing_cycle}
                    <div className="hint">
                      {subscription.next_renewal_date
                        ? `Next renewal ${formatDate(subscription.next_renewal_date)}`
                        : 'No next renewal'}
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )
        }
      </DataView>
    </>
  )
}

export default SubscriptionsPage
