import { useEffect, useState } from 'react'
import { readError } from './api/request.ts'

export type Result<T> =
  | { state: 'loading' }
  | { state: 'error'; message: string }
  | { state: 'ready'; data: T }

/**
 * Load the data of a page when it opens. Call reload to load it again, for example
 * after a change. Old data stays visible until the new data has arrived.
 */
export function useData<T>(load: () => Promise<T>): { result: Result<T>; reload: () => void } {
  const [result, setResult] = useState<Result<T>>({ state: 'loading' })
  const [attempt, setAttempt] = useState(1)

  useEffect(() => {
    let isOutdated = false
    load().then(
      (data) => !isOutdated && setResult({ state: 'ready', data }),
      (error) => !isOutdated && setResult({ state: 'error', message: readError(error) }),
    )
    return () => {
      isOutdated = true
    }
    // Only a new attempt loads again. "load" is a new function each time the page is drawn.
  }, [attempt])

  function reload() {
    setResult((old) => (old.state === 'error' ? { state: 'loading' } : old))
    setAttempt((old) => old + 1)
  }

  return { result, reload }
}
