import { Link } from 'react-router'
import { fetchSubscriptions } from '../api/subscriptions.ts'
import DataView from '../components/DataView.tsx'
import RenewalList, { findRenewals, type Renewal } from '../components/RenewalList.tsx'
import { formatMonth } from '../dates.ts'
import { useData } from '../useData.ts'

function RenewalsPage() {
  const { result, reload } = useData(fetchSubscriptions)

  return (
    <>
      <h1>Renewals</h1>
      <p>
        Each active subscription appears once, with its next renewal, even if it renews every week.
      </p>
      <DataView result={result} reload={reload}>
        {(subscriptions) => {
          const months = groupByMonth(findRenewals(subscriptions))
          return months.length === 0 ? (
            <div className="card">
              <p>You have no upcoming renewals, because no subscription is active.</p>
              <p>
                <Link to="/subscriptions">All subscriptions</Link>
              </p>
            </div>
          ) : (
            months.map(({ month, renewals }) => (
              <section key={month}>
                <h2>{month}</h2>
                <RenewalList renewals={renewals} className="card list" />
              </section>
            ))
          )
        }}
      </DataView>
    </>
  )
}

/** The renewals are sorted by date, so those of one month follow each other. */
function groupByMonth(renewals: Renewal[]): { month: string; renewals: Renewal[] }[] {
  const months: { month: string; renewals: Renewal[] }[] = []
  for (const renewal of renewals) {
    const month = formatMonth(renewal.next_renewal_date)
    const last = months.at(-1)
    if (last?.month === month) {
      last.renewals.push(renewal)
    } else {
      months.push({ month, renewals: [renewal] })
    }
  }
  return months
}

export default RenewalsPage
