import { useAction } from '../useAction.ts'
import Dialog from './Dialog.tsx'

type Props = {
  title: string
  text: string
  /** Names the action, such as "Delete permanently". */
  confirmText: string
  action: () => Promise<void>
  onGoBack: () => void
}

/** Ask before an action. If it fails, the dialog stays open and shows the message. */
function ConfirmDialog({ title, text, confirmText, action, onGoBack }: Props) {
  const { isRunning, error, run } = useAction()

  return (
    <Dialog title={title} onEscape={isRunning ? undefined : onGoBack}>
      <p>{text}</p>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="buttons">
        <button className="secondary" onClick={onGoBack} disabled={isRunning}>
          Go back
        </button>
        <button className="danger" onClick={() => run(action)} disabled={isRunning}>
          {confirmText}
        </button>
      </div>
    </Dialog>
  )
}

export default ConfirmDialog
