const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

// The example is only used at /?preview=1. The dashboard reads Django by default.
export const previewReport = {
  range: { start: '2026-12-14', end: '2026-12-20' },
  summary: {
    shopify_total_sales: 1000,
    shopify_total_orders: 100,
    meta_claimed_sales: 560,
    meta_claimed_conversions: 56,
    google_claimed_sales: 310,
    google_claimed_conversions: 30,
  },
}

const dateFormat = new Intl.DateTimeFormat('en-US', {
  month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC',
})

export function formatRange({ start, end }) {
  const first = new Date(start)
  const last = new Date(end)
  if (start === end) return dateFormat.format(first)
  if (start.slice(0, 7) === end.slice(0, 7)) {
    return dateFormat.format(first).replace(',', ' - ' + last.getUTCDate() + ',')
  }
  return dateFormat.format(first) + ' - ' + dateFormat.format(last)
}

export function money(value) {
  if (value == null) return '—'
  return Number(value).toLocaleString('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: Number.isInteger(Number(value)) ? 0 : 2,
  })
}

export function count(value) {
  return value == null ? '—' : Number(value).toLocaleString('en-US')
}

async function fetchDay(date, signal) {
  const response = await fetch(`${API_BASE_URL}/api/analytics/first-party-summary/?date=${date}`, { signal })
  if (!response.ok) throw new Error('Report request failed for ' + date)
  return response.json()
}

export async function loadReport({ start, end }, signal) {
  // Django returns one day per request. Read a few days at a time.
  const day = new Date(start)
  const last = new Date(end)
  const totals = {}
  while (day <= last) {
    const requests = []
    while (day <= last && requests.length < 4) {
      requests.push(fetchDay(day.toISOString().slice(0, 10), signal))
      day.setUTCDate(day.getUTCDate() + 1)
    }
    const reports = await Promise.all(requests)
    for (const report of reports) {
      // All the summary fields are additive counts or amounts with up to two decimals.
      for (const [key, value] of Object.entries(report)) {
        if (value == null || !Number.isFinite(Number(value))) {
          throw new Error('Incomplete report')
        }
        totals[key] = (totals[key] ?? 0) + Math.round(Number(value) * 100)
      }
    }
  }
  for (const key of Object.keys(totals)) totals[key] /= 100
  return totals
}
