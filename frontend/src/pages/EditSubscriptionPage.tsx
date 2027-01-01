import { Link, useLocation, useNavigate, useParams } from 'react-router'
import { fetchCategories } from '../api/categories.ts'
import {
  changeSubscription,
  fetchSubscription,
  type Subscription,
  type SubscriptionInput,
} from '../api/subscriptions.ts'
import DataView from '../components/DataView.tsx'
import SubscriptionForm from '../components/SubscriptionForm.tsx'
import { useData } from '../useData.ts'

function EditSubscriptionPage() {
  const { id = '' } = useParams()
  const navigate = useNavigate()
  // The details page sets this if the subscription cannot be activated without a date.
  const needsDate = useLocation().state?.needsDate === true
  const { result, reload } = useData(() =>
    Promise.all([fetchSubscription(id), fetchCategories()]),
  )

  async function handleSave(subscription: Subscription, input: SubscriptionInput) {
    await changeSubscription(subscription.id, findChanges(subscription, input))
    await navigate(`/subscriptions/${subscription.id}`, { replace: true })
  }

  return (
    <>
      <p>
        <Link to="/subscriptions">All subscriptions</Link>
      </p>
      <h1>Edit subscription</h1>
      <DataView result={result} reload={reload}>
        {([subscription, categories]) => (
          <div className="card">
            {needsDate && (
              <p className="notice" role="status">
                Enter a renewal date first. Then you can activate the subscription.
              </p>
            )}
            <SubscriptionForm
              categories={categories}
              subscription={subscription}
              dateHint="The original date from which later renewals are calculated."
              buttonText="Save"
              save={(input) => handleSave(subscription, input)}
              goBackTo={`/subscriptions/${subscription.id}`}
            />
          </div>
        )}
      </DataView>
    </>
  )
}

/** Return only the fields that the user has changed. */
function findChanges(saved: Subscription, input: SubscriptionInput): Partial<SubscriptionInput> {
  // The notes field of a browser uses only one kind of line break.
  const old = { ...saved, notes: saved.notes?.replace(/\r\n?/g, '\n') ?? null }
  const fields = Object.keys(input) as (keyof SubscriptionInput)[]
  return Object.fromEntries(
    fields.filter((field) => input[field] !== old[field]).map((field) => [field, input[field]]),
  )
}

export default EditSubscriptionPage
