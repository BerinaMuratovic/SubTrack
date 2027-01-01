import Dialog from './Dialog.tsx'

/** Explain why the login page opens. Nothing happens until the user confirms. */
function ExpiredLogin({ onConfirm }: { onConfirm: () => void }) {
  return (
    <Dialog title="Your login has expired">
      <p>Log in again. Entries that were not saved are lost.</p>
      <div className="buttons">
        <button onClick={onConfirm}>Go to login</button>
      </div>
    </Dialog>
  )
}

export default ExpiredLogin
