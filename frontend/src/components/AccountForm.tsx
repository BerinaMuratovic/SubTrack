import type { SubmitEvent } from 'react'
import type { Account } from '../api/auth.ts'
import { useAuth } from '../auth.tsx'
import { useAction } from '../useAction.ts'

type Props = {
  buttonText: string
  /** Tells password managers whether to suggest a new or a saved password. */
  passwordType: 'new-password' | 'current-password'
  passwordHint?: string
  send: (email: string, password: string) => Promise<Account>
}

/** The form for registration and login. The backend alone checks the input. */
function AccountForm({ buttonText, passwordType, passwordHint, send }: Props) {
  const { setStatus } = useAuth()
  const { isRunning, error, run } = useAction()

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    // Without this, the browser would load a new page.
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    void run(async () => {
      // LoginGuard then opens the dashboard.
      setStatus(await send(String(data.get('email')), String(data.get('password'))))
    })
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <label>
        Email
        <input name="email" type="email" autoComplete="username" />
      </label>
      <label>
        Password
        <input name="password" type="password" autoComplete={passwordType} />
      </label>
      {passwordHint && <p className="hint">{passwordHint}</p>}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <button disabled={isRunning}>{buttonText}</button>
    </form>
  )
}

export default AccountForm
