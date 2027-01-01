import { createCategory, fetchCategories } from '../api/categories.ts'
import CategoryForm from '../components/CategoryForm.tsx'
import CategoryItem from '../components/CategoryItem.tsx'
import DataView from '../components/DataView.tsx'
import { useData } from '../useData.ts'

function CategoriesPage() {
  const { result, reload } = useData(fetchCategories)

  async function handleCreate(name: string) {
    await createCategory(name)
    reload()
  }

  return (
    <>
      <h1>Categories</h1>
      <div className="card">
        <CategoryForm label="New category" buttonText="Add category" save={handleCreate} />
      </div>
      <h2>Your categories</h2>
      <DataView result={result} reload={reload}>
        {(categories) =>
          categories.length === 0 ? (
            <p>You have no categories yet. Add one above, for example Streaming.</p>
          ) : (
            <ul className="card list">
              {categories.map((category) => (
                <CategoryItem key={category.id} category={category} reload={reload} />
              ))}
            </ul>
          )
        }
      </DataView>
    </>
  )
}

export default CategoriesPage
