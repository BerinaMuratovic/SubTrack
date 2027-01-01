import { request } from './request.ts'

export type Total = { currency: string; monthly: string; yearly: string }

/** Both category fields are null for subscriptions without a category. */
export type CategoryTotal = Total & { category_id: number | null; category_name: string | null }

/** Only active subscriptions count. The backend calculates all amounts. */
export type Spending = {
  active_subscriptions: number
  /** One entry for each currency, in alphabetical order. */
  totals: Total[]
  categories: CategoryTotal[]
}

export function fetchSpending(): Promise<Spending> {
  return request('GET', '/spending')
}
