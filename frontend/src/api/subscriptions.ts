import { request } from './request.ts'

/** The same values as in the backend, which checks them. */
export const CURRENCIES = [
  'EUR',
  'USD',
  'GBP',
  'CHF',
  'BAM',
  'RSD',
  'SEK',
  'NOK',
  'DKK',
  'PLN',
  'CZK',
  'HUF',
  'CAD',
  'AUD',
]
export const BILLING_CYCLES = ['weekly', 'monthly', 'quarterly', 'yearly']

export type Status = 'active' | 'paused' | 'cancelled'

/** The fields of the form. The price is text, because numbers are not exact. */
export type SubscriptionInput = {
  service_name: string
  category_id: number | null
  price: string
  currency: string
  billing_cycle: string
  renewal_date: string | null
  notes: string | null
}

export type Subscription = SubscriptionInput & {
  id: number
  status: Status
  monthly_cost: string
  yearly_cost: string
  /** Calculated by the backend. It is missing unless the subscription is active. */
  next_renewal_date: string | null
  created_at: string
  updated_at: string
}

/** The backend puts the next renewal first. */
export function fetchSubscriptions(): Promise<Subscription[]> {
  return request('GET', '/subscriptions')
}

/** The ID comes from the address of the page, so it can be any text. */
export function fetchSubscription(id: string): Promise<Subscription> {
  return request('GET', `/subscriptions/${encodeURIComponent(id)}`)
}

/** The backend makes every new subscription active. */
export function createSubscription(input: SubscriptionInput): Promise<Subscription> {
  return request('POST', '/subscriptions', input)
}

/** Fields that are not in the changes stay the same. */
export function changeSubscription(
  id: number,
  changes: Partial<SubscriptionInput & { status: Status }>,
): Promise<Subscription> {
  return request('PATCH', `/subscriptions/${id}`, changes)
}

export function deleteSubscription(id: number): Promise<void> {
  return request('DELETE', `/subscriptions/${id}`)
}
