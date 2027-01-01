import type { ReactNode } from 'react'
import type { Result } from '../useData.ts'

type Props<T> = {
  result: Result<T>
  reload: () => void
  /** Draws the page after the data has arrived. */
  children: (data: T) => ReactNode
}

/** Show that data is loading, an error with a button to try again, or the data. */
function DataView<T>({ result, reload, children }: Props<T>) {
  if (result.state === 'loading') {
    return <p role="status">Loading…</p>
  }
  if (result.state === 'error') {
    return (
      <div className="card">
        <p className="error" role="alert">
          {result.message}
        </p>
        <button onClick={reload}>Try again</button>
      </div>
    )
  }
  return children(result.data)
}

export default DataView
