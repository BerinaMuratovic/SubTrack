import { Link } from 'react-router'
import { fetchSpending, type Spending } from '../api/spending.ts'
import { fetchSubscriptions, type Subscription } from '../api/subscriptions.ts'
import CategoryBars from '../components/CategoryBars.tsx'
import DataView from '../components/DataView.tsx'
import LargestExpenses from '../components/LargestExpenses.tsx'
import RenewalList, { findRenewals } from '../components/RenewalList.tsx'
import { isWithinDays } from '../dates.ts'
import { formatAmount } from '../money.ts'
import { useData } from '../useData.ts'

const UPCOMING_DAYS = 30

function load() {
  return Promise.all([fetchSpending(), fetchSubscriptions()])
}

function DashboardPage() {
  const { result, reload } = useData(load)

  return (
    <>
      <h1>Dashboard</h1>
      <DataView result={result} reload={reload}>
        {([spending, subscriptions]) =>
          spending.active_subscriptions === 0 ? (
            <NothingActive hasSubscriptions={subscriptions.length > 0} />
          ) : (
            <Overview spending={spending} subscriptions={subscriptions} />
          )
        }
      </DataView>
    </>
  )
}

function NothingActive({ hasSubscriptions }: { hasSubscriptions: boolean }) {
  return (
    <div className="card">
      <p>
        {hasSubscriptions
          ? 'None of your subscriptions is active, so there is no spending to show.'
          : 'You have no subscriptions yet.'}
      </p>
      <p>
        {hasSubscriptions ? (
          <Link to="/subscriptions">All subscriptions</Link>
        ) : (
          <Link to="/subscriptions/new">Create your first subscription</Link>
        )}
      </p>
    </div>
  )
}

/** The four parts of the dashboard. Different currencies are never mixed. */
function Overview(props: { spending: Spending; subscriptions: Subscription[] }) {
  const { spending, subscriptions } = props
  const active = subscriptions.filter((subscription) => subscription.status === 'active')
  const upcoming = findRenewals(subscriptions).filter((renewal) =>
    isWithinDays(renewal.next_renewal_date, UPCOMING_DAYS),
  )

  return (
    <div className="dashboard">
      <section className="card wide">
        <h2>Summary</h2>
        <p>
          {spending.active_subscriptions === 1
            ? '1 active subscription'
            : `${spending.active_subscriptions} active subscriptions`}
        </p>
        <ul className="totals">
          {spending.totals.map((total) => (
            <li key={total.currency}>
              <strong>{formatAmount(total.currency, total.monthly)}</strong> per month
              <div className="hint">{formatAmount(total.currency, total.yearly)} per year</div>
            </li>
          ))}
        </ul>
      </section>

      <section className="card wide">
        <h2>Renewals in the next {UPCOMING_DAYS} days</h2>
        {upcoming.length === 0 ? (
          <p>Nothing renews in the next {UPCOMING_DAYS} days.</p>
        ) : (
          <RenewalList renewals={upcoming} className="list" />
        )}
        <p>
          <Link to="/renewals">All renewals</Link>
        </p>
      </section>

      <section className="card">
        <h2>Spending by category per month</h2>
        {spending.totals.map(({ currency }) => (
          <section key={currency}>
            <h3>{currency}</h3>
            <CategoryBars
              categories={spending.categories.filter((category) => category.currency === currency)}
            />
          </section>
        ))}
      </section>

      <section className="card">
        <h2>Largest expenses</h2>
        {spending.totals.map(({ currency }) => (
          <section key={currency}>
            <h3>{currency}</h3>
            <LargestExpenses
              subscriptions={active.filter((subscription) => subscription.currency === currency)}
            />
          </section>
        ))}
      </section>
    </div>
  )
}

export default DashboardPage
