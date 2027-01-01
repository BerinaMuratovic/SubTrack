import type { SubmitEvent } from 'react'
import { Link } from 'react-router'
import type { Category } from '../api/categories.ts'
import { RequestError } from '../api/request.ts'
import {
  BILLING_CYCLES,
  CURRENCIES,
  type Subscription,
  type SubscriptionInput,
} from '../api/subscriptions.ts'
import { useAction } from '../useAction.ts'

type Props = {
  categories: Category[]
  /** The saved values, when a subscription is edited. */
  subscription?: Subscription
  dateHint: string
  buttonText: string
  save: (input: SubscriptionInput) => Promise<void>
  /** The address of the page before. */
  goBackTo: string
}

/** The form for creating and editing. The backend decides whether the input is valid. */
function SubscriptionForm(props: Props) {
  const { categories, subscription, dateHint, buttonText, save, goBackTo } = props
  const { isRunning, error, run } = useAction()

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    void run(() => save(readForm(form)))
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <label>
        Name
        <input name="service_name" defaultValue={subscription?.service_name} autoComplete="off" />
      </label>
      <label>
        Category
        <select name="category_id" defaultValue={subscription?.category_id ?? ''}>
          <option value="">No category</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </select>
      </label>
      <div className="fields">
        <label>
          Price
          {/* Phones show a keyboard with numbers and the decimal separator. */}
          <input
            name="price"
            inputMode="decimal"
            defaultValue={subscription?.price}
            autoComplete="off"
          />
        </label>
        <label>
          Currency
          <select name="currency" defaultValue={subscription?.currency}>
            {CURRENCIES.map((currency) => (
              <option key={currency}>{currency}</option>
            ))}
          </select>
        </label>
        <label>
          Billing cycle
          <select name="billing_cycle" defaultValue={subscription?.billing_cycle ?? 'monthly'}>
            {BILLING_CYCLES.map((cycle) => (
              <option key={cycle}>{cycle}</option>
            ))}
          </select>
        </label>
      </div>
      <label>
        Renewal date
        <input
          name="renewal_date"
          type="date"
          min="2000-01-01"
          max="2100-12-31"
          defaultValue={subscription?.renewal_date ?? ''}
          aria-describedby="date-hint"
        />
      </label>
      <p className="hint" id="date-hint">
        {dateHint}
      </p>
      <label>
        Notes
        <textarea name="notes" rows={4} defaultValue={subscription?.notes ?? ''} />
      </label>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="buttons">
        <button disabled={isRunning}>{buttonText}</button>
        <Link className="button secondary" to={goBackTo}>
          Go back
        </Link>
      </div>
    </form>
  )
}

function readForm(form: HTMLFormElement): SubscriptionInput {
  const data = new FormData(form)
  const read = (name: string) => String(data.get(name))

  // The browser reports an incomplete date as empty, which would delete the saved date.
  const dateField = form.elements.namedItem('renewal_date') as HTMLInputElement
  if (dateField.validity.badInput) {
    throw new RequestError('The renewal date is incomplete or does not exist.')
  }
  return {
    service_name: read('service_name'),
    category_id: read('category_id') === '' ? null : Number(read('category_id')),
    // A comma is changed into a point. Nothing is rounded.
    price: read('price').trim().replace(',', '.'),
    currency: read('currency'),
    billing_cycle: read('billing_cycle'),
    renewal_date: read('renewal_date') || null,
    notes: read('notes') || null,
  }
}

export default SubscriptionForm
