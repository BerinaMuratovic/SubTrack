import { Link } from 'react-router'
import type { Subscription } from '../api/subscriptions.ts'
import { formatDate } from '../dates.ts'
import { formatAmount } from '../money.ts'

export type Renewal = Subscription & { next_renewal_date: string }

/** Keep only subscriptions with a next renewal. Only active ones have such a date. */
export function findRenewals(subscriptions: Subscription[]): Renewal[] {
  return subscriptions.filter(
    (subscription): subscription is Renewal => subscription.next_renewal_date !== null,
  )
}

type Props = {
  renewals: Renewal[]
  className: string
}

/** Renewals with date, name and price, in the order of the backend: the next one first. */
function RenewalList({ renewals, className }: Props) {
  return (
    <ul className={className}>
      {renewals.map((renewal) => (
        <li key={renewal.id}>
          <time dateTime={renewal.next_renewal_date}>{formatDate(renewal.next_renewal_date)}</time>
          <Link to={`/subscriptions/${renewal.id}`}>{renewal.service_name}</Link>
          <div>{formatAmount(renewal.currency, renewal.price)}</div>
        </li>
      ))}
    </ul>
  )
}

export default RenewalList
