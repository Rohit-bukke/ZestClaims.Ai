import { useEffect, useState } from "react";
import { api } from "./api/client";
import { AnalyticsSection } from "./components/AnalyticsSection";
import { FilterBar } from "./components/FilterBar";
import { FloatingAssistant } from "./components/FloatingAssistant";
import { KpiCard } from "./components/KpiCard";
import { Sidebar } from "./components/Sidebar";
import { TelemetryRow } from "./components/TelemetryRow";
import { Topbar } from "./components/Topbar";

export default function App() {
  const [darkMode, setDarkMode] = useState(true);
  const [health, setHealth] = useState(null);
  const [filterOptions, setFilterOptions] = useState({
    insurance_types: [],
    claim_statuses: [],
    min_date: "",
    max_date: "",
  });
  const [filters, setFilters] = useState({
    insurance_types: [],
    claim_statuses: [],
    start_date: "",
    end_date: "",
  });

  const [metrics, setMetrics] = useState(null);
  const [weeklyTrends, setWeeklyTrends] = useState([]);
  const [insuranceBreakdown, setInsuranceBreakdown] = useState([]);
  const [statusBreakdown, setStatusBreakdown] = useState([]);
  const [denials, setDenials] = useState([]);
  const [arBreakdown, setArBreakdown] = useState([]);
  const [recentClaims, setRecentClaims] = useState([]);

  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [rowLimit, setRowLimit] = useState(15);
  const [filtersReady, setFiltersReady] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", darkMode ? "dark" : "light");
  }, [darkMode]);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSearch(searchQuery), 250);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  useEffect(() => {
    let active = true;
    Promise.all([api.getHealth(), api.getFilters()])
      .then(([healthData, opts]) => {
        if (!active) return;
        setHealth(healthData);
        setFilterOptions(opts);
        setFilters((prev) => ({
          ...prev,
          start_date: opts.min_date || "",
          end_date: opts.max_date || "",
        }));
        setFiltersReady(true);
      })
      .catch((err) => {
        if (active) setError(err.message || "Failed to connect to FastAPI backend.");
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!filtersReady) return;
    let active = true;
    Promise.all([
      api.getMetrics(filters),
      api.getWeeklyTrends(filters),
      api.getInsuranceBreakdown(filters),
      api.getStatusBreakdown(filters),
      api.getDenialBreakdown(filters, 8),
      api.getArBreakdown(filters),
    ])
      .then(([m, weekly, ins, st, den, ar]) => {
        if (!active) return;
        setMetrics(m);
        setWeeklyTrends(weekly);
        setInsuranceBreakdown(ins);
        setStatusBreakdown(st);
        setDenials(den);
        setArBreakdown(ar);
        setError("");
      })
      .catch((err) => {
        if (active) setError(err.message || "Failed to load dashboard metrics.");
      });
    return () => {
      active = false;
    };
  }, [filters, filtersReady]);

  useEffect(() => {
    if (!filtersReady) return;
    let active = true;
    api
      .getRecentClaims(filters, { limit: rowLimit, search_query: debouncedSearch })
      .then((rows) => {
        if (active) setRecentClaims(rows);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [filters, filtersReady, rowLimit, debouncedSearch]);

  const resetFilters = () => {
    setFilters({
      insurance_types: [],
      claim_statuses: [],
      start_date: filterOptions.min_date || "",
      end_date: filterOptions.max_date || "",
    });
    setSearchQuery("");
  };

  const claimSeries = weeklyTrends.map((d) => d.claim_count);
  const paidSeries = weeklyTrends.map((d) => d.paid_count);
  const deniedSeries = weeklyTrends.map((d) => d.denied_count);
  const billedSeries = weeklyTrends.map((d) => d.total_billed);

  return (
    <div className="hud-shell">
      <Sidebar health={health} />

      <main className="hud-main">
        <Topbar
          darkMode={darkMode}
          onToggleDarkMode={() => setDarkMode((d) => !d)}
          health={health}
        />

        <FilterBar
          options={filterOptions}
          filters={filters}
          onChange={setFilters}
          onReset={resetFilters}
        />

        {error && (
          <div className="hud-card" style={{ borderColor: "var(--warn)", color: "var(--warn)" }}>
            {error}
          </div>
        )}

        {metrics && (
          <>
            <section className="hud-kpi-grid">
              <KpiCard
                label="Total Claims"
                value={Number(metrics.total_claims).toLocaleString()}
                delta={`+${Number(metrics.collection_rate_pct).toFixed(1)}% collected`}
                sparkValues={claimSeries}
                kind="area"
                uid="claims"
              />
              <KpiCard
                label="Paid Claims"
                value={Number(metrics.paid_claims).toLocaleString()}
                delta={`$${Math.round(metrics.total_paid).toLocaleString()} paid`}
                sparkValues={paidSeries}
                kind="bars"
                uid="paid"
              />
              <KpiCard
                label="Denied Claims"
                value={Number(metrics.denied_claims).toLocaleString()}
                delta={`${Number(metrics.denial_rate_pct).toFixed(2)}% denial rate`}
                warn={metrics.denial_rate_pct > 15}
                sparkValues={deniedSeries}
                kind="line"
                uid="denied"
              />
              <KpiCard
                label="Total Billed"
                value={`$${Math.round(metrics.total_billed).toLocaleString()}`}
                delta={`$${Math.round(metrics.revenue_gap).toLocaleString()} gap`}
                warn={metrics.revenue_gap > 0}
                sparkValues={billedSeries}
                kind="filled"
                uid="billed"
              />
            </section>

            <TelemetryRow
              metrics={metrics}
              weeklyTrends={weeklyTrends}
              insuranceBreakdown={insuranceBreakdown}
              arBreakdown={arBreakdown}
            />

            <AnalyticsSection
              denials={denials}
              insuranceBreakdown={insuranceBreakdown}
              statusBreakdown={statusBreakdown}
              recentClaims={recentClaims}
              searchQuery={searchQuery}
              rowLimit={rowLimit}
              onSearchChange={setSearchQuery}
              onLimitChange={setRowLimit}
            />
          </>
        )}
      </main>

      <FloatingAssistant />
    </div>
  );
}
