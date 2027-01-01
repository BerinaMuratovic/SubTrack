import { useState } from 'react'
import { deleteCategory, renameCategory, type Category } from '../api/categories.ts'
import CategoryForm from './CategoryForm.tsx'
import ConfirmDialog from './ConfirmDialog.tsx'
import Dialog from './Dialog.tsx'

type Props = {
  category: Category
  /** Loads the list again after a change. */
  reload: () => void
}

/** One category in the list, with its buttons and their dialogs. */
function CategoryItem({ category, reload }: Props) {
  const [openDialog, setOpenDialog] = useState<'rename' | 'delete' | null>(null)

  function close() {
    setOpenDialog(null)
  }

  async function handleRename(name: string) {
    await renameCategory(category.id, name)
    close()
    reload()
  }

  async function handleDelete() {
    await deleteCategory(category.id)
    close()
    reload()
  }

  return (
    <li>
      <span>{category.name}</span>
      {/* Screen readers also read the name, because every row has the same buttons. */}
      <button
        className="secondary"
        aria-label={`Rename ${category.name}`}
        onClick={() => setOpenDialog('rename')}
      >
        Rename
      </button>
      <button
        className="secondary"
        aria-label={`Delete ${category.name}`}
        onClick={() => setOpenDialog('delete')}
      >
        Delete
      </button>
      {openDialog === 'rename' && (
        <Dialog title="Rename category" onEscape={close}>
          <CategoryForm
            label="Name"
            buttonText="Save"
            name={category.name}
            save={handleRename}
            onGoBack={close}
          />
        </Dialog>
      )}
      {openDialog === 'delete' && (
        <ConfirmDialog
          title="Delete this category?"
          text={
            `${category.name} is deleted permanently. ` +
            'Its subscriptions are kept, but without a category.'
          }
          confirmText="Delete category"
          action={handleDelete}
          onGoBack={close}
        />
      )}
    </li>
  )
}

export default CategoryItem
