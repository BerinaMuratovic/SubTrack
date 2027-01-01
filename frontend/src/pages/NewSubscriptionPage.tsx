import { useNavigate } from 'react-router'
import { fetchCategories } from '../api/categories.ts'
import { createSubscription, type SubscriptionInput } from '../api/subscriptions.ts'
import DataView from '../components/DataView.tsx'
import SubscriptionForm from '../components/SubscriptionForm.tsx'
import { useData } from '../useData.ts'

function NewSubscriptionPage() {
  const navigate = useNavigate()
  const { result, reload } = useData(fetchCategories)

  async function handleSave(input: SubscriptionInput) {
    const subscription = await createSubscription(input)
    // Replace the form, so that going back does not open it again.
    await navigate(`/subscriptions/${subscription.id}`, { replace: true })
  }

  return (
    <>
      <h1>New subscription</h1>
      <DataView result={result} reload={reload}>
        {(categories) => (
          <div className="card">
            <SubscriptionForm
              categories={categories}
              dateHint="Any date on which it renews. Later renewals are calculated from it."
              buttonText="Create subscription"
              save={handleSave}
              goBackTo="/subscriptions"
            />
          </div>
        )}
      </DataView>
    </>
  )
}

export default NewSubscriptionPage
