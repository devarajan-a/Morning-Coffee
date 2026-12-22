import { useEffect, useRef, useState } from 'react'
import { count, formatRange, loadReport, money, previewReport } from './report'
import SalesChart from './SalesChart'
import './App.css'

const preview = new URLSearchParams(window.location.search).get('preview') === '1'
const sampleDay = { start: '2026-12-12', end: '2026-12-12' }

function Chevron() {
  return (
    <svg className="chevron" width="22" height="22" viewBox="0 0 22 22" aria-hidden="true">
      <path d="m4 8 7 7 7-7" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function Gear() {
  return (
    <svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" aria-hidden="true">
      <path d="M10.4 2h3.2l.8 2.6 2.2.9 2.4-1.1 2.2 2.3-1.1 2.4.9 2.1 2.2.8v3.1l-2.5.8-.9 2.1 1.1 2.4-2.3 2.2-2.4-1.1-2.1.9-.8 2.4h-3.1l-.8-2.4-2.1-.9-2.4 1.1-2.2-2.2L3.8 18l-.9-2.1-2.4-.8V12l2.4-.8.9-2.1-1.1-2.4 2.2-2.3 2.4 1.1 2.1-.9Z" transform="translate(1 0) scale(.92) translate(0 -1)" strokeLinejoin="round" />
      <circle cx="12" cy="11.5" r="3.4" />
    </svg>
  )
}

function Dropdown({ className, trigger, children }) {
  const menu = useRef(null)

  useEffect(() => {
    const element = menu.current
    function closeOutside(event) {
      if (!element.contains(event.target)) element.open = false
    }
    document.addEventListener('pointerdown', closeOutside)
    return () => document.removeEventListener('pointerdown', closeOutside)
  }, [])

  function closeOnEscape(event) {
    if (event.key === 'Escape') {
      menu.current.open = false
      menu.current.querySelector('summary').focus()
    }
  }

  return (
    <details ref={menu} name="controls" className={className} onKeyDown={closeOnEscape}
      onBlur={(event) => {
        if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {
          event.currentTarget.open = false
        }
      }}>
      <summary>{trigger}</summary>
      <div className="popover">{children}</div>
    </details>
  )
}

function Header({ showComparison, setShowComparison }) {
  return (
    <header className="topbar">
      <div className="brand">
        <img src="/favicon.svg" width="30" height="31" alt="" />
        Morning Coffee
      </div>
      <Dropdown className="settings" trigger={<><Gear /><span>Settings</span></>}>
        <h2>Report settings</h2>
        {!preview && (
          <label className="toggle">
            <input type="checkbox" checked={showComparison}
              onChange={(event) => setShowComparison(event.target.checked)} />
            Show 1PD comparison
          </label>
        )}
        <a href={preview ? '/' : '/?preview=1'}>
          {preview ? 'Return to Django report' : 'Open example preview'}
        </a>
      </Dropdown>
      <Dropdown className="profile" trigger={<><span className="sr-only">Account </span><span className="avatar">DR</span><Chevron /></>}>
        <h2>MorningCoffee Demo Account</h2>
        <p>{preview ? 'Example preview' : 'Attribution workspace'}</p>
      </Dropdown>
    </header>
  )
}

function Filters({ range, setRange }) {
  function applyRange(event) {
    event.preventDefault()
    const form = event.currentTarget
    const { start, end } = form.elements
    if (end.value && end.value < start.value) {
      end.setCustomValidity('Choose an end date on or after the start date.')
      end.reportValidity()
      return
    }
    setRange({ start: start.value, end: end.value || start.value })
    const menu = form.closest('details')
    menu.open = false
    menu.querySelector('summary').focus()
  }

  return (
    <div className="filters">
      <Dropdown className="filter date-filter" trigger={
        <><span><small>Date range</small>{formatRange(range)}</span><Chevron /></>
      }>
        {preview ? (
          <>
            <p>The preview uses the example week shown in the design.</p>
            <a href="/">Choose dates in the Django report</a>
          </>
        ) : (
          <form key={range.start + range.end} onSubmit={applyRange}
            onChange={(event) => event.currentTarget.elements.end.setCustomValidity('')}>
            <label>Start date<input type="date" name="start" defaultValue={range.start} required /></label>
            <label>End date (optional)
              <input type="date" name="end" defaultValue={range.end === range.start ? '' : range.end} />
            </label>
            <button type="submit">Apply dates</button>
          </form>
        )}
      </Dropdown>
      <Dropdown className="filter campaign-filter" trigger={
        <><span><small>Campaign</small>All campaigns</span><Chevron /></>
      }>
        <h2>All campaigns</h2>
        <p>This report combines all campaigns. Individual campaign totals aren’t available here yet.</p>
      </Dropdown>
    </div>
  )
}

function SalesFigures({ amount, orders, loading }) {
  return (
    <div className="figures">
      <p className="amount">{loading ? '…' : money(amount)}</p>
      <p className="orders">
        from <strong>{count(orders)}</strong> {orders === 1 ? 'order' : 'orders'}
      </p>
    </div>
  )
}

function PlatformSales({ platform, amount, orders, loading }) {
  return (
    <article className={'card platform-card ' + platform.toLowerCase()}>
      <div className="card-heading">
        <h2>{platform}-reported sales</h2>
        <span className="badge">{platform} Ads</span>
      </div>
      <SalesFigures amount={amount} orders={orders} loading={loading} />
    </article>
  )
}

function Comparison({ data }) {
  const rows = [
    ['Shopify', data.shopify_total_orders, data.shopify_total_orders - data.no_first_party_event,
      data.shopify_total_sales, data.first_party_total_sales],
    ['Google', data.google_claimed_conversions, data.google,
      data.google_claimed_sales, data.google_first_party_sales],
    ['Meta', data.meta_claimed_conversions, data.meta,
      data.meta_claimed_sales, data.meta_first_party_sales],
  ]
  const others = data.unattributed + data.ambiguous + data.no_first_party_event

  return (
    <section className="card comparison">
      <h2>How the sources line up</h2>
      <div className="table-scroll" tabIndex={0} role="region" aria-label="First-party comparison table">
        <table>
          <thead>
            <tr>
              <th scope="col">Source</th>
              <th scope="col">Reported orders</th>
              <th scope="col">1PD orders</th>
              <th scope="col">Reported sales</th>
              <th scope="col">1PD sales</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([source, orders, trackedOrders, sales, trackedSales]) => (
              <tr key={source}>
                <th scope="row">{source}</th>
                <td>{count(orders)}</td>
                <td>{count(trackedOrders)}</td>
                <td>{money(sales)}</td>
                <td>{money(trackedSales)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>Others ({count(others)}) include orders with no tracked event, neither click ID or both click IDs.</p>
    </section>
  )
}

export default function App() {
  const [range, setRange] = useState(preview ? previewReport.range : sampleDay)
  const [summary, setSummary] = useState(preview ? previewReport.summary : null)
  const [error, setError] = useState(false)
  const [showComparison, setShowComparison] = useState(false)
  const loading = !summary && !error

  useEffect(() => {
    if (preview) return
    const controller = new AbortController()
    setSummary(null)
    setError(false)
    loadReport(range, controller.signal)
      .then((report) => {
        if (!controller.signal.aborted) setSummary(report)
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true)
      })
    return () => controller.abort()
  }, [range])

  return (
    <div className="app-shell">
      <Header showComparison={showComparison} setShowComparison={setShowComparison} />
      <main>
        <p className="breadcrumb">Workspace <span>/</span> Attribution</p>
        <div className="report-header">
          <div className="intro">
            <h1>Overview</h1>
            <p>Compare Shopify sales with the conversion value reported by your ad platforms.</p>
          </div>
          <Filters range={range} setRange={setRange} />
        </div>

        <p className="sr-only" role="status">
          {loading ? 'Loading sales' : summary && 'Sales loaded for ' + formatRange(range)}
        </p>
        {error && (
          <div className="report-error" role="alert">
            <span>Couldn’t load sales for this date range.</span>
            <button onClick={() => setRange({ ...range })}>Retry</button>
            <a href="/?preview=1">Open example preview</a>
          </div>
        )}

        <section className="sales-grid" aria-label="Sales overview" aria-busy={loading}>
          <article className="card total-card">
            <h2>Total sales</h2>
            <SalesFigures amount={summary?.shopify_total_sales} orders={summary?.shopify_total_orders}
              loading={loading} />
          </article>
          <PlatformSales platform="Meta" amount={summary?.meta_claimed_sales}
            orders={summary?.meta_claimed_conversions} loading={loading} />
          <PlatformSales platform="Google" amount={summary?.google_claimed_sales}
            orders={summary?.google_claimed_conversions} loading={loading} />
          <SalesChart meta={summary?.meta_claimed_sales} google={summary?.google_claimed_sales}
            loading={loading} />
        </section>

        <p className="note">Shopify shows actual sales. Meta and Google report their own sales, which may overlap.</p>
        {showComparison && summary && <Comparison data={summary} />}
      </main>
    </div>
  )
}
