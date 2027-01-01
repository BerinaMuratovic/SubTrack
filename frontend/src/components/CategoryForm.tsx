import type { SubmitEvent } from 'react'
import { useAction } from '../useAction.ts'

type Props = {
  label: string
  buttonText: string
  /** The name at the beginning, when a category is renamed. */
  name?: string
  save: (name: string) => Promise<void>
  /** Adds the button "Go back". */
  onGoBack?: () => void
}

/** The form for a new category and for renaming. After an error, it keeps the name. */
function CategoryForm({ label, buttonText, name, save, onGoBack }: Props) {
  const { isRunning, error, run } = useAction()

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    void run(async () => {
      await save(String(new FormData(form).get('name')))
      form.reset()
    })
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <label>
        {label}
        <input name="name" defaultValue={name} autoComplete="off" />
      </label>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="buttons">
        {onGoBack && (
          <button type="button" className="secondary" onClick={onGoBack} disabled={isRunning}>
            Go back
          </button>
        )}
        <button disabled={isRunning}>{buttonText}</button>
      </div>
    </form>
  )
}

export default CategoryForm
