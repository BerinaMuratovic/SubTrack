import { useId, useLayoutEffect, useRef, type ReactNode } from 'react'

type Props = {
  title: string
  /** What the Escape key does. Without it, the dialog stays open. */
  onEscape?: () => void
  children: ReactNode
}

/** A message over the page. The browser keeps the keyboard focus inside it. */
function Dialog({ title, onEscape, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null)
  const titleId = useId()

  function open() {
    if (ref.current && !ref.current.open) {
      ref.current.showModal()
    }
  }

  useLayoutEffect(() => {
    const dialog = ref.current
    open()
    // Closing it before React removes it returns the focus to the button that opened it.
    return () => dialog?.close()
  }, [])

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      onCancel={(event) => {
        // React alone decides when the dialog disappears.
        event.preventDefault()
        onEscape?.()
      }}
      // Some browsers close it anyway when Escape is pressed twice.
      onClose={open}
    >
      <h2 id={titleId}>{title}</h2>
      {children}
    </dialog>
  )
}

export default Dialog
