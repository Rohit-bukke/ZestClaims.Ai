import { Download } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { downloadCsv } from "../api/client";

const STATUS_COLORS = {
  Paid: "var(--accent)",
  "Under Review": "var(--accent-secondary)",
  Denied: "var(--warn)",
};

function BarTooltip({ active, payload, label, currencyField }) {
  if (!active || !payload || !payload.length) return null;
  const item = payload[0].payload;
  return (
    <div
      style={{
        background: "var(--bg-card)",
        border: "1px solid var(--border-solid)",
        borderRadius: 8,
        padding: "0.5rem 0.7rem",
        fontSize: "0.78rem",
        color: "var(--text-primary)",
        boxShadow: "var(--shadow-drawer)",
      }}
    >
      <div style={{ fontWeight: 600, marginBottom: 4 }}>{label}</div>
      <div>
        Count: <strong>{payload[0].value}</strong>
      </div>
      {currencyField && item[currencyField] !== undefined && (
        <div>
          Exposure: <strong>${Number(item[currencyField]).toLocaleString()}</strong>
        </div>
      )}
    </div>
  );
}

export function AnalyticsSection({
  denials,
  insuranceBreakdown,
  statusBreakdown,
  recentClaims,
  searchQuery,
  rowLimit,
  onSearchChange,
  onLimitChange,
}) {
  return (
    <>
      <section className="hud-analytics-grid">
        {/* Top Denial Reason Codes */}
        <div className="hud-card">
          <div className="hud-panel-head">
            <span className="hud-panel-title">Top Denial Reason Codes</span>
            <span className="hud-panel-pill">EXPOSURE</span>
          </div>
          {denials.length > 0 ? (
            <ResponsiveContainer width="100%" height={270}>
              <BarChart
                data={denials}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 10, bottom: 4 }}
              >
                <CartesianGrid stroke="var(--grid-line)" strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" tick={{ fill: "var(--text-muted)", fontSize: 11 }} />
                <YAxis
                  type="category"
                  dataKey="reason_code"
                  width={185}
                  tickMargin={6}
                  interval={0}
                  tick={{ fill: "var(--text-primary)", fontSize: 11 }}
                />
                <Tooltip content={<BarTooltip currencyField="denied_billed" />} />
                <Bar dataKey="denied_count" fill="var(--warn)" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="hud-panel-caption">No denied claims in the selected cohort.</div>
          )}
        </div>

        {/* Insurance-Wise Performance & Status */}
        <div className="hud-card">
          <div className="hud-panel-head">
            <span className="hud-panel-title">Insurance-Wise Performance &amp; Status</span>
            <span className="hud-panel-pill">PAYER LEDGER</span>
          </div>

          <div className="hud-table-wrap" style={{ marginBottom: "0.9rem" }}>
            <table className="hud-table">
              <thead>
                <tr>
                  <th>Payer</th>
                  <th>Claims</th>
                  <th>Total Billed</th>
                  <th>Total Paid</th>
                  <th>Collection Rate</th>
                  <th>Denial Rate</th>
                </tr>
              </thead>
              <tbody>
                {insuranceBreakdown.map((row) => (
                  <tr key={row.insurance_type}>
                    <td>{row.insurance_type}</td>
                    <td>{Number(row.claim_count).toLocaleString()}</td>
                    <td>${Number(row.total_billed).toLocaleString(undefined, { minimumFractionDigits: 2 })}</td>
                    <td>${Number(row.total_paid).toLocaleString(undefined, { minimumFractionDigits: 2 })}</td>
                    <td>{Number(row.collection_rate_pct).toFixed(2)}%</td>
                    <td>{Number(row.denial_rate_pct).toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {statusBreakdown.length > 0 && (
            <ResponsiveContainer width="100%" height={135}>
              <BarChart
                data={statusBreakdown}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 10, bottom: 4 }}
              >
                <CartesianGrid stroke="var(--grid-line)" strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" tick={{ fill: "var(--text-muted)", fontSize: 11 }} />
                <YAxis
                  type="category"
                  dataKey="claim_status"
                  width={105}
                  interval={0}
                  tick={{ fill: "var(--text-primary)", fontSize: 11 }}
                />
                <Tooltip content={<BarTooltip />} />
                <Bar dataKey="claim_count" radius={[0, 5, 5, 0]}>
                  {statusBreakdown.map((entry) => (
                    <Cell
                      key={entry.claim_status}
                      fill={STATUS_COLORS[entry.claim_status] || "var(--accent-secondary)"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </section>

      {/* Searchable Recent Claims Activity */}
      <section className="hud-card">
        <div className="hud-panel-head">
          <span className="hud-panel-title">Recent Claims Activity</span>
          <span className="hud-panel-pill">AUDIT LOG</span>
        </div>

        <div className="hud-search-row">
          <input
            id="recent-claims-search"
            name="recent_claims_search"
            type="text"
            className="hud-input"
            aria-label="Filter recent claims by Claim ID, Provider ID, Procedure Code, or Diagnosis Code"
            placeholder="Filter by Claim ID, Provider ID, Procedure Code, or Diagnosis Code..."
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
          />
          <select
            id="recent-claims-limit"
            name="recent_claims_limit"
            className="hud-select"
            value={rowLimit}
            onChange={(e) => onLimitChange(Number(e.target.value))}
            aria-label="Rows to display"
          >
            <option value={15}>15 rows</option>
            <option value={30}>30 rows</option>
            <option value={50}>50 rows</option>
          </select>
          <button
            type="button"
            className="hud-btn"
            onClick={() => downloadCsv(recentClaims, "zestclaims_filtered_claims.csv")}
            disabled={recentClaims.length === 0}
          >
            <Download size={14} />
            <span>Export CSV</span>
          </button>
        </div>

        {recentClaims.length > 0 ? (
          <div className="hud-table-wrap">
            <table className="hud-table">
              <thead>
                <tr>
                  <th>Claim ID</th>
                  <th>Service Date</th>
                  <th>Payer</th>
                  <th>CPT</th>
                  <th>ICD</th>
                  <th>Billed</th>
                  <th>Paid</th>
                  <th>Status</th>
                  <th>Outcome</th>
                </tr>
              </thead>
              <tbody>
                {recentClaims.map((c) => (
                  <tr key={c.claim_id}>
                    <td>{c.claim_id}</td>
                    <td>{c.date_of_service}</td>
                    <td>{c.insurance_type}</td>
                    <td>{c.procedure_code}</td>
                    <td>{c.diagnosis_code}</td>
                    <td>${Number(c.billed_amount).toFixed(2)}</td>
                    <td>${Number(c.paid_amount).toFixed(2)}</td>
                    <td>{c.claim_status}</td>
                    <td>{c.outcome}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="hud-panel-caption">
            No recent claims match your current filters or search query.
          </div>
        )}
      </section>
    </>
  );
}
