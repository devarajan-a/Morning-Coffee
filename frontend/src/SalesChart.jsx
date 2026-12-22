export default function SalesChart({ meta, google, loading }) {
  const total = meta + google
  const hasSales = total > 0 && meta >= 0 && google >= 0
  const metaShare = hasSales ? 100 * meta / total : 0
  const googleShare = 100 - metaShare

  return (
    <article className="card chart-card">
      <h2>Google vs. Meta sales</h2>
      <p>Platform-reported sales value</p>
      <div className="chart-area">
        {/* The adjacent legend provides the chart data as readable text. */}
        <svg className="donut" viewBox="0 0 140 140" aria-hidden="true">
          <g transform="rotate(-90 70 70)" fill="none" strokeWidth="36">
            <circle cx="70" cy="70" r="51" stroke={hasSales ? 'var(--google)' : '#e5eaf2'} />
            {hasSales && (
              <circle cx="70" cy="70" r="51" stroke="var(--meta)" pathLength="100"
                strokeDasharray={metaShare + ' ' + googleShare} />
            )}
          </g>
        </svg>
        {hasSales ? (
          <dl className="chart-legend">
            <div className="meta"><dt>Meta</dt><dd>{metaShare.toFixed(1)}%</dd></div>
            <div className="google"><dt>Google</dt><dd>{googleShare.toFixed(1)}%</dd></div>
          </dl>
        ) : (
          <p>{loading ? 'Loading…' : total === 0 ? 'No sales' : 'Unavailable'}</p>
        )}
      </div>
    </article>
  )
}
