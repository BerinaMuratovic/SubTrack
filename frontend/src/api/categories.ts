import { request } from './request.ts'

export type Category = { id: number; name: string }

/** The backend sorts the categories by name. */
export function fetchCategories(): Promise<Category[]> {
  return request('GET', '/categories')
}

export function createCategory(name: string): Promise<Category> {
  return request('POST', '/categories', { name })
}

export function renameCategory(id: number, name: string): Promise<Category> {
  return request('PATCH', `/categories/${id}`, { name })
}

/** Return the name for the category_id of a subscription. */
export function findCategoryName(categories: Category[], id: number | null): string {
  return categories.find((category) => category.id === id)?.name ?? 'No category'
}

/** The backend keeps the subscriptions of the category. */
export function deleteCategory(id: number): Promise<void> {
  return request('DELETE', `/categories/${id}`)
}
