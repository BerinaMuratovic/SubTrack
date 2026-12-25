import { useEffect, useState } from 'react'
import { fetchHealth, type HealthStatus } from './api/health.ts'

type PageStatus = 'checking' | HealthStatus

const MESSAGES: Record<PageStatus, string> = {
  checking: 'Checking the connection…',
  available: 'The backend and database are available.',
  'database-unavailable': 'The backend is available, but the database is unavailable.',
  'backend-unavailable': 'The backend cannot be reached or is not working correctly.',
}

function App() {
  const [status, setStatus] = useState<PageStatus>('checking')

  // Check once, when the page loads.
  useEffect(() => {
    void fetchHealth().then(setStatus)
  }, [])

  return (
    <main>
      <h1>SubTrack</h1>
      <p>Manage your recurring subscriptions in one place.</p>
      <p className={`status ${status}`} role="status">
        {MESSAGES[status]}
      </p>
    </main>
  )
}

export default App
