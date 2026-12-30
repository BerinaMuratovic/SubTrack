import { useState } from 'react'
import { logOut, RequestError, type Account } from '../api/auth.ts'
import { useAuth } from '../auth.tsx'

function StartPage() {
  const { status, setStatus } = useAuth()
  const [error, setError] = useState('')
  // LoginGuard shows this page only to logged-in users.
  const account = status as Account

  async function handleLogOut() {
    setError('')
    try {
      await logOut()
      setStatus('logged-out')
    } catch (error) {
      setError(error instanceof RequestError ? error.message : 'Something went wrong.')
    }
  }

  return (
    <>
      <p>
        You are logged in as <strong>{account.email}</strong>.
      </p>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <button onClick={handleLogOut}>Log out</button>
    </>
  )
}

export default StartPage
