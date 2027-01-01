import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { changeSubscription, deleteSubscription, type Subscription } from '../api/subscriptions.ts'
import { useAction } from '../useAction.ts'
import ConfirmDialog from './ConfirmDialog.tsx'

type Props = {
  subscription: Subscription
  /** Loads the subscription again after a change. */
  reload: () => void
}

/** The buttons below the details, and the confirmations. */
function SubscriptionActions({ subscription, reload }: Props) {
  const { id, service_name: name, status } = subscription
  const navigate = useNavigate()
  const { isRunning, error, run } = useAction()
  const [openDialog, setOpenDialog] = useState<'cancel' | 'delete' | null>(null)

  async function pause() {
    await changeSubscription(id, { status: 'paused' })
    reload()
  }

  async function activate() {
    if (subscription.renewal_date === null) {
      // The edit page reads this and explains what is missing.
      await navigate(`/subscriptions/${id}/edit`, { state: { needsDate: true } })
      return
    }
    await changeSubscription(id, { status: 'active' })
    reload()
  }

  async function handleCancel() {
    await changeSubscription(id, { status: 'cancelled' })
    setOpenDialog(null)
    reload()
  }

  async function handleDelete() {
    await deleteSubscription(id)
    // Replace this page, because it no longer exists when the user goes back.
    await navigate('/subscriptions', { replace: true })
  }

  return (
    <>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="buttons">
        <Link className="button" to={`/subscriptions/${id}/edit`}>
          Edit
        </Link>
        <button
          className="secondary"
          onClick={() => run(status === 'active' ? pause : activate)}
          disabled={isRunning}
        >
          {status === 'active' ? 'Pause' : 'Activate'}
        </button>
        {status !== 'cancelled' && (
          <button
            className="secondary"
            onClick={() => setOpenDialog('cancel')}
            disabled={isRunning}
          >
            Cancel subscription
          </button>
        )}
        <button className="secondary" onClick={() => setOpenDialog('delete')} disabled={isRunning}>
          Delete
        </button>
      </div>
      {openDialog === 'cancel' && (
        <ConfirmDialog
          title="Cancel this subscription?"
          text={
            `${name} stays in SubTrack with the status cancelled. ` +
            'It no longer counts as spending and has no upcoming renewals. ' +
            'You can activate it again later. ' +
            'This does not cancel your contract with the provider.'
          }
          confirmText="Cancel subscription"
          action={handleCancel}
          onGoBack={() => setOpenDialog(null)}
        />
      )}
      {openDialog === 'delete' && (
        <ConfirmDialog
          title="Delete this subscription?"
          text={
            `${name} is deleted permanently, including its notes and reminder data. ` +
            'This cannot be undone. To keep the record, cancel the subscription instead.'
          }
          confirmText="Delete permanently"
          action={handleDelete}
          onGoBack={() => setOpenDialog(null)}
        />
      )}
    </>
  )
}

export default SubscriptionActions
