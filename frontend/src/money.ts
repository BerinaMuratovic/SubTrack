/*
 * Amounts from the backend are text with exactly two decimals, such as "12.99".
 * They are shown unchanged. Only sorting and the length of bars need numbers, and
 * they use whole cents, because floating-point numbers are not exact.
 */

export function formatAmount(currency: string, amount: string): string {
  return `${currency} ${amount}`
}

/** "12.99" becomes 1299n. BigInt cannot read a decimal point. */
export function toCents(amount: string): bigint {
  return BigInt(amount.replace('.', ''))
}

/** Sort the highest amount first. Use this only for amounts in the same currency. */
export function compareAmounts(first: string, second: string): number {
  const difference = toCents(second) - toCents(first)
  return difference > 0n ? 1 : difference < 0n ? -1 : 0
}

/** Return the length of a bar from 0 to 1000, rounded down. The largest has 1000. */
export function calculateShare(amount: string, largest: string): number {
  const largestCents = toCents(largest)
  return largestCents === 0n ? 0 : Number((toCents(amount) * 1000n) / largestCents)
}
