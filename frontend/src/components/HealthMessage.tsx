import { useEffect, useState } from 'react'
import { useLocation } from 'react-router'
import { fetchHealth, type HealthStatus } from '../api/health.ts'

const SECONDS_BETWEEN_CHECKS = 5

const MESSAGES: Record<HealthStatus, string> = {
  available: '',
  'database-unavailable': 'The backend is available, but the database is unavailable.',
  'backend-unavailable': 'The backend cannot be reached or is not working correctly.',
}

/** Show a message only if the backend or the database is unavailable. */
function HealthMessage() {
  const { pathname } = useLocation()
  const [status, setStatus] = useState<HealthStatus>('available')

  // Check whenever another page opens. During a problem, check again until it is solved.
  useEffect(() => {
    let isOutdated = false
    let timer: number | undefined

    async function check() {
      const newStatus = await fetchHealth()
      if (isOutdated) {
        return
      }
      setStatus(newStatus)
      if (newStatus !== 'available') {
        timer = window.setTimeout(check, SECONDS_BETWEEN_CHECKS * 1000)
      }
    }

    void check()
    return () => {
      isOutdated = true
      window.clearTimeout(timer)
    }
  }, [pathname])

  if (status === 'available') {
    return null
  }
  return (
    <p className="connection" role="alert">
      {MESSAGES[status]}
    </p>
  )
}

export default HealthMessage
