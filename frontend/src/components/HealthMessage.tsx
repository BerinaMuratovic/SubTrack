import { useEffect, useState } from 'react'
import { fetchHealth, type HealthStatus } from '../api/health.ts'

type PageStatus = 'checking' | HealthStatus

const MESSAGES: Record<PageStatus, string> = {
  checking: 'Checking the connection…',
  available: 'The backend and database are available.',
  'database-unavailable': 'The backend is available, but the database is unavailable.',
  'backend-unavailable': 'The backend cannot be reached or is not working correctly.',
}

function HealthMessage() {
  const [status, setStatus] = useState<PageStatus>('checking')

  // Check once, when the page loads.
  useEffect(() => {
    void fetchHealth().then(setStatus)
  }, [])

  return (
    <p className={`status ${status}`} role="status">
      {MESSAGES[status]}
    </p>
  )
}

export default HealthMessage
