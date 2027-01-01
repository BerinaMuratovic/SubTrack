/*
 * Dates from the backend are text, such as "2027-01-31". They are only split and never
 * converted, because another time zone could change the day.
 */

const MONTHS = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
]

/** "2027-01-31" becomes "31 Jan 2027". */
export function formatDate(date: string): string {
  const [year, month, day] = date.split('-').map(Number)
  return `${day} ${MONTHS[month - 1].slice(0, 3)} ${year}`
}

/** "2027-01-31" becomes "January 2027". */
export function formatMonth(date: string): string {
  const [year, month] = date.split('-').map(Number)
  return `${MONTHS[month - 1]} ${year}`
}

/** Check whether a date is today or at most this many days later. Today is in UTC. */
export function isWithinDays(date: string, days: number, now = new Date()): boolean {
  const last = new Date(now)
  last.setUTCDate(last.getUTCDate() + days)
  // Dates in this form have the same order as text.
  return toDateText(now) <= date && date <= toDateText(last)
}

function toDateText(time: Date): string {
  return time.toISOString().slice(0, 10)
}
