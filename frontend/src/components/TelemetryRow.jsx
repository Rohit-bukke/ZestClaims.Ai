import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

function ZoneRing({ pct, color }) {
  const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
  const r = 16;
  const c = 2 * Math.PI * r;
  const dash = (clamped / 100) * c;
  return (
    <svg width="42" height="42" viewBox="0 0 42 42">
      <circle cx="21" cy="21" r={r} fill="none" stroke="var(--track-bg)" strokeWidth="4.5" />
      <circle
        cx="21"
        cy="21"
        r={r}
        fill="none"
        stroke={color}
        strokeWidth="4.5"
        strokeDasharray={`${dash.toFixed(1)} ${c.toFixed(1)}`}
        strokeLinecap="round"
        transform="rotate(-90 21 21)"
      />
    </svg>
  );
}

function HudTooltip({ active, payload, label }) {
  if (!active || !payload || !payload.length) return null;
  return (
    <div
      style={{
        background: "var(--bg-card)",
        border: "1px solid var(--border-solid)",
        borderRadius: 8,
        padding: "0.55rem 0.75rem",
        fontSize: "0.78rem",
        color: "var(--text-primary)",
        boxShadow: "var(--shadow-drawer)",
      }}
    >
      <div style={{ color: "var(--text-muted)", marginBottom: 4, fontWeight: 600 }}>{label}</div>
      {payload.map((entry) => (
        <div key={entry.dataKey} style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span
            style={{
              width: 8,
              height: 8,
              borderRadius: "50%",
              background: entry.color,
              display: "inline-block",
            }}
          />
          <span>{entry.name}:</span>
          <strong>${Number(entry.value || 0).toLocaleString()}</strong>
        </div>
      ))}
    </div>
  );
}

export function TelemetryRow({ metrics, weeklyTrends, insuranceBreakdown, arBreakdown }) {
  const collectedPct = metrics?.collection_rate_pct ?? 0;
  const gapPct = Math.max(0, 100 - collectedPct);
  const totalFollowups = arBreakdown.reduce((acc, r) => acc + Number(r.follow_up_count || 0), 0);
  const maxExposure = Math.max(...arBreakdown.map((r) => Number(r.unpaid_exposure || 0)), 1);
  const payerCount = insuranceBreakdown.length;

  return (
    <section className="hud-telemetry-grid">
      {/* Panel 1: Revenue & Collection Telemetry */}
      <div className="hud-card hud-panel">
        <div className="hud-panel-head">
          <span className="hud-panel-title">Revenue &amp; Collection Telemetry</span>
          <span className="hud-panel-pill">WEEKLY</span>
        </div>

        <div className="hud-zone-row">
          <div className="hud-zone-item">
            <ZoneRing pct={collectedPct} color="var(--accent)" />
            <div>
              <div className="hud-zone-title">Total Paid (Collected)</div>
              <div className="hud-zone-val">${Math.round(metrics?.total_paid || 0).toLocaleString()}</div>
              <div className="hud-zone-bar">
                <div
                  style={{
                    width: `${Math.min(100, collectedPct)}%`,
                    height: "100%",
                    background: "var(--accent)",
                  }}
                />
              </div>
            </div>
          </div>

          <div className="hud-zone-item">
            <ZoneRing pct={gapPct} color="var(--warn)" />
            <div>
              <div className="hud-zone-title">Revenue Gap (At Risk)</div>
              <div className="hud-zone-val">${Math.round(metrics?.revenue_gap || 0).toLocaleString()}</div>
              <div className="hud-zone-bar">
                <div
                  style={{
                    width: `${Math.min(100, gapPct)}%`,
                    height: "100%",
                    background: "var(--warn)",
                  }}
                />
              </div>
            </div>
          </div>
        </div>

        <div style={{ flex: 1, minHeight: 220 }}>
          {weeklyTrends.length > 0 ? (
            <ResponsiveContainer width="100%" height={225}>
              <AreaChart data={weeklyTrends} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="billedGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--accent-secondary)" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="var(--accent-secondary)" stopOpacity={0.02} />
                  </linearGradient>
                  <linearGradient id="paidGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--accent)" stopOpacity={0.32} />
                    <stop offset="95%" stopColor="var(--accent)" stopOpacity={0.03} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--grid-line)" strokeDasharray="3 3" />
                <XAxis
                  dataKey="period_start"
                  tick={{ fill: "var(--text-muted)", fontSize: 11 }}
                  stroke="var(--grid-line)"
                  minTickGap={24}
                />
                <YAxis
                  tick={{ fill: "var(--text-muted)", fontSize: 11 }}
                  stroke="var(--grid-line)"
                  tickFormatter={(v) => `$${Math.round(v / 1000)}k`}
                />
                <Tooltip content={<HudTooltip />} />
                <Legend wrapperStyle={{ fontSize: "12px", color: "var(--text-primary)" }} />
                <Area
                  type="monotone"
                  dataKey="total_billed"
                  name="Billed"
                  stroke="var(--accent-secondary)"
                  strokeWidth={2}
                  fill="url(#billedGrad)"
                />
                <Area
                  type="monotone"
                  dataKey="total_paid"
                  name="Paid"
                  stroke="var(--accent)"
                  strokeWidth={2.2}
                  fill="url(#paidGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="hud-panel-caption">No weekly revenue data matches the active filters.</div>
          )}
        </div>
      </div>

      {/* Panel 2: Payer Collection Rates */}
      <div className="hud-card hud-panel">
        <div className="hud-panel-head">
          <span className="hud-panel-title">Payer Collection Rates</span>
          <span className="hud-panel-pill">
            {payerCount} {payerCount === 1 ? "PAYER" : "PAYERS"}
          </span>
        </div>

        <div>
          {insuranceBreakdown.map((row) => {
            const pct = Number(row.collection_rate_pct || 0);
            const width = Math.max(4, Math.min(100, pct));
            return (
              <div key={row.insurance_type} className="hud-skill-row">
                <div className="hud-skill-meta">
                  <span>
                    <span className="hud-skill-name">{row.insurance_type}</span>
                    <span className="hud-skill-sub">({row.claim_count} claims)</span>
                  </span>
                  <span className="hud-skill-pct">{pct.toFixed(1)}%</span>
                </div>
                <div className="hud-skill-track">
                  <div className="hud-skill-fill" style={{ width: `${width}%` }}>
                    <span className="hud-skill-knob" />
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        <div className="hud-panel-caption">
          Share of billed revenue successfully collected per payer.
        </div>
      </div>

      {/* Panel 3: AR & Follow-Up Queue */}
      <div className="hud-card hud-panel">
        <div className="hud-panel-head">
          <span className="hud-panel-title">AR &amp; Follow-Up Queue</span>
          <span className="hud-panel-pill">{totalFollowups.toLocaleString()} FOLLOW-UPS</span>
        </div>

        <div>
          {arBreakdown.map((row) => {
            const exposure = Number(row.unpaid_exposure || 0);
            const share = Math.max(4, Math.min(100, (exposure / maxExposure) * 100));
            const isOpen = String(row.ar_status || "").toLowerCase() !== "closed";
            return (
              <div key={row.ar_status} className="hud-skill-row">
                <div className="hud-skill-meta">
                  <span>
                    <span className="hud-skill-name">{row.ar_status}</span>
                    <span className="hud-skill-sub">
                      ({row.claim_count} claims • {row.follow_up_count} follow-ups)
                    </span>
                  </span>
                  <span className="hud-skill-pct">${Math.round(exposure).toLocaleString()}</span>
                </div>
                <div className="hud-skill-track">
                  <div
                    className={`hud-skill-fill ${isOpen ? "warn" : ""}`}
                    style={{ width: `${share}%` }}
                  >
                    <span className={`hud-skill-knob ${isOpen ? "warn" : ""}`} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        <div className="hud-panel-caption">
          Unpaid revenue gap &amp; follow-up backlog grouped by AR status.
        </div>
      </div>
    </section>
  );
}
