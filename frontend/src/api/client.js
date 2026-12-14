const API_BASE = "/api";

function buildQuery(params = {}) {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([key, val]) => {
    if (Array.isArray(val)) {
      val.forEach((item) => {
        if (item !== null && item !== undefined && item !== "") {
          sp.append(key, item);
        }
      });
    } else if (val !== null && val !== undefined && val !== "") {
      sp.append(key, String(val));
    }
  });
  const qs = sp.toString();
  return qs ? `?${qs}` : "";
}

async function fetchJson(path, options) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  getHealth: () => fetchJson("/health"),
  getFilters: () => fetchJson("/filters"),
  getMetrics: (filters) => fetchJson(`/metrics${buildQuery(filters)}`),
  getWeeklyTrends: (filters) => fetchJson(`/analytics/weekly-trends${buildQuery(filters)}`),
  getInsuranceBreakdown: (filters) => fetchJson(`/analytics/insurance${buildQuery(filters)}`),
  getStatusBreakdown: (filters) => fetchJson(`/analytics/status${buildQuery(filters)}`),
  getDenialBreakdown: (filters, limit = 8) =>
    fetchJson(`/analytics/denials${buildQuery({ ...filters, limit })}`),
  getArBreakdown: (filters) => fetchJson(`/analytics/ar${buildQuery(filters)}`),
  getRecentClaims: (filters, { limit = 15, search_query = "" } = {}) =>
    fetchJson(`/claims/recent${buildQuery({ ...filters, limit, search_query })}`),
  askChatbot: (question) =>
    fetchJson("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    }),
};

export function downloadCsv(rows, filename) {
  if (!rows || !rows.length) return;
  const cols = Object.keys(rows[0]);
  const escape = (v) => {
    const str = v === null || v === undefined ? "" : String(v);
    return /[",\n]/.test(str) ? `"${str.replace(/"/g, '""')}"` : str;
  };
  const lines = [cols.join(","), ...rows.map((r) => cols.map((c) => escape(r[c])).join(","))];
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
