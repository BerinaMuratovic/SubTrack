import type { CategoryTotal } from '../api/spending.ts'
import { calculateShare, compareAmounts, formatAmount } from '../money.ts'

/** Horizontal bars for the categories of one currency, the highest amount first. */
function CategoryBars({ categories }: { categories: CategoryTotal[] }) {
  const sorted = categories.toSorted((first, second) =>
    compareAmounts(first.monthly, second.monthly),
  )

  return (
    <ul className="bars">
      {sorted.map((category) => {
        // From 0 to 1000. This is never shown as an amount.
        const share = calculateShare(category.monthly, sorted[0].monthly)
        return (
          <li key={category.category_id}>
            <span>{category.category_name ?? 'No category'}</span>
            <span>{formatAmount(category.currency, category.monthly)}</span>
            {/* Screen readers skip the bar, because the amount is already written above. */}
            <div className="track" aria-hidden="true">
              <div style={{ width: `${share / 10}%` }} />
            </div>
          </li>
        )
      })}
    </ul>
  )
}

export default CategoryBars
