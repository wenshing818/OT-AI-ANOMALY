import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

const fallbackAlerts = [
  { minute: 105, asset: 'PLC-LAB-01', severity: 'high', metric: 'pressure_bar', value: 6.72, baseline_mean: 5.21, z_score: 18.9, reason: 'pressure_bar moved 18.9 sigma from its rolling baseline.', recommended_action: 'Verify pressure relief path and compare with a redundant sensor.' },
  { minute: 132, asset: 'PLC-LAB-01', severity: 'high', metric: 'vibration_mm_s', value: 5.48, baseline_mean: 2.08, z_score: 13.6, reason: 'vibration_mm_s moved 13.6 sigma from its rolling baseline.', recommended_action: 'Inspect rotating equipment and check for mechanical looseness.' },
  { minute: 155, asset: 'PLC-LAB-01', severity: 'high', metric: 'request_rate', value: 381, baseline_mean: 119, z_score: 29.1, reason: 'request_rate moved 29.1 sigma from its rolling baseline.', recommended_action: 'Check for scanning/flooding source and review firewall/allow-list rules.' },
]

const fallbackReadings = Array.from({ length: 180 }, (_, minute) => ({
  minute,
  temperature_c: 62 + Math.sin(minute / 25) * 2 + (minute >= 70 && minute < 82 ? (minute - 69) * 1.4 : 0),
  pressure_bar: 5.2 + Math.sin(minute / 31) * 0.15 + (minute === 105 || minute === 106 ? 1.5 : 0),
  vibration_mm_s: 2.1 + (minute >= 132 && minute < 138 ? 3.4 : 0),
  request_rate: 120 + (minute >= 155 && minute < 163 ? 260 : 0),
}))

const metrics = [
  ['temperature_c', 'Temperature', '°C'],
  ['pressure_bar', 'Pressure', 'bar'],
  ['vibration_mm_s', 'Vibration', 'mm/s'],
  ['request_rate', 'Request rate', '/min'],
]

function Sparkline({ readings, metric, alerts }) {
  const values = readings.map((r) => Number(r[metric]) || 0)
  const min = Math.min(...values)
  const max = Math.max(...values)
  const range = max - min || 1
  const points = values.map((v, i) => `${(i / Math.max(values.length - 1, 1)) * 100},${34 - ((v - min) / range) * 30}`).join(' ')
  const alertMinutes = new Set(alerts.filter((a) => a.metric === metric).map((a) => a.minute))
  return (
    <svg className="spark" viewBox="0 0 100 36" preserveAspectRatio="none" aria-label={`${metric} trend`}>
      <polyline points={points} fill="none" stroke="currentColor" strokeWidth="1.6" vectorEffect="non-scaling-stroke" />
      {readings.filter((r) => alertMinutes.has(r.minute)).map((r) => (
        <circle key={r.minute} cx={(r.minute / Math.max(readings.length - 1, 1)) * 100} cy={34 - (((Number(r[metric]) || 0) - min) / range) * 30} r="1.8" fill="#ff5c7a" />
      ))}
    </svg>
  )
}

function App() {
  const [alerts, setAlerts] = useState(fallbackAlerts)
  const [readings, setReadings] = useState(fallbackReadings)
  const [assets, setAssets] = useState([{ id: 'PLC-LAB-01', type: 'PLC (lab simulator)', zone: 'Level 1 lab' }])
  const [source, setSource] = useState('sample data — start the Go API for live demo data')
  const [selected, setSelected] = useState(null)
  const [severity, setSeverity] = useState('all')

  useEffect(() => {
    async function load() {
      try {
        const [alertRes, assetRes, readingRes] = await Promise.all([
          fetch('/api/alerts'), fetch('/api/assets'), fetch('/api/readings'),
        ])
        if (!alertRes.ok || !assetRes.ok) throw new Error('api unavailable')
        const alertData = await alertRes.json()
        const assetData = await assetRes.json()
        if (Array.isArray(alertData.alerts) && alertData.alerts.length) setAlerts(alertData.alerts)
        if (Array.isArray(assetData) && assetData.length) setAssets(assetData)
        if (readingRes.ok) {
          const readingData = await readingRes.json()
          if (Array.isArray(readingData.readings) && readingData.readings.length) setReadings(readingData.readings)
        }
        setSource('live from Go API · synthetic data only')
      } catch {
        setSource('sample data — start the Go API for live demo data')
      }
    }
    load()
  }, [])

  const visible = useMemo(
    () => alerts.filter((a) => severity === 'all' || a.severity === severity),
    [alerts, severity],
  )
  const high = alerts.filter((a) => a.severity === 'high').length
  const active = selected || visible[0] || alerts[0]

  return (
    <main>
      <header>
        <div>
          <p className="eyebrow">OT SECURITY · APPLIED AI FOR OT</p>
          <h1>Operator Dashboard</h1>
          <p className="sub">Explainable anomaly detection for a synthetic PLC lab. No real OT system is connected.</p>
        </div>
        <span className="badge">{source}</span>
      </header>

      <section className="stats">
        <article><span>Asset</span><strong>{assets[0]?.id}</strong><small>{assets[0]?.type} · {assets[0]?.zone}</small></article>
        <article><span>Readings</span><strong>{readings.length}</strong><small>synthetic telemetry minutes</small></article>
        <article><span>Alerts</span><strong>{alerts.length}</strong><small>{high} high severity</small></article>
        <article><span>Detector</span><strong>Rolling z-score</strong><small>30-minute baseline · threshold 3.5σ</small></article>
      </section>

      <section className="grid">
        {metrics.map(([key, label, unit]) => {
          const latest = readings[readings.length - 1]?.[key]
          const count = alerts.filter((a) => a.metric === key).length
          return (
            <article className="card metric" key={key}>
              <div className="row"><h2>{label}</h2><span>{count} alerts</span></div>
              <strong>{latest != null ? Number(latest).toFixed(key === 'request_rate' ? 0 : 2) : '—'} <small>{unit}</small></strong>
              <Sparkline readings={readings} metric={key} alerts={alerts} />
            </article>
          )
        })}
      </section>

      <section className="layout">
        <article className="card">
          <div className="row">
            <h2>Alerts</h2>
            <select value={severity} onChange={(e) => { setSeverity(e.target.value); setSelected(null) }} aria-label="Filter by severity">
              <option value="all">All severity</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
            </select>
          </div>
          <div className="alerts">
            {visible.map((alert, i) => (
              <button key={`${alert.minute}-${alert.metric}-${i}`} className={active === alert ? 'alert active' : 'alert'} onClick={() => setSelected(alert)}>
                <span className={`pill ${alert.severity}`}>{alert.severity}</span>
                <span><b>Minute {alert.minute} · {alert.metric}</b><small>{alert.reason}</small></span>
                <strong>{Number(alert.z_score).toFixed(1)}σ</strong>
              </button>
            ))}
            {!visible.length && <p className="empty">No alerts at this severity.</p>}
          </div>
        </article>

        <article className="card detail">
          <p className="eyebrow">WHY THIS ALERT FIRED</p>
          {active ? (
            <>
              <h2>{active.metric}</h2>
              <dl>
                <div><dt>Asset</dt><dd>{active.asset}</dd></div>
                <div><dt>Minute</dt><dd>{active.minute}</dd></div>
                <div><dt>Observed</dt><dd>{active.value}</dd></div>
                <div><dt>Baseline mean</dt><dd>{active.baseline_mean}</dd></div>
                <div><dt>Deviation</dt><dd>{active.z_score}σ</dd></div>
              </dl>
              <h3>Explanation</h3>
              <p>{active.reason}</p>
              <h3>Recommended operator action</h3>
              <p className="action">{active.recommended_action}</p>
            </>
          ) : <p>No alert selected.</p>}
        </article>
      </section>

      <footer>Python detector → Go API → React dashboard · synthetic data only · OT-safe by design</footer>
    </main>
  )
}

createRoot(document.getElementById('root')).render(<React.StrictMode><App /></React.StrictMode>)
