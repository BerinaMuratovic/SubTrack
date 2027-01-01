import { useState } from 'react'
import { readError } from './api/request.ts'

/** Run a request after a click or a form, and keep its state for the page. */
export function useAction() {
  const [isRunning, setIsRunning] = useState(false)
  const [error, setError] = useState('')

  async function run(action: () => Promise<void>) {
    setError('')
    setIsRunning(true)
    try {
      await action()
    } catch (error) {
      setError(readError(error))
    } finally {
      setIsRunning(false)
    }
  }

  return { isRunning, error, run }
}
