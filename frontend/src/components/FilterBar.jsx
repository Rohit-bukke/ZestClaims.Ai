import { useEffect, useRef, useState } from "react";
import { Check, ChevronDown, RotateCcw, X } from "lucide-react";

function MultiSelect({ label, placeholder, options, selected, onChange }) {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef(null);

  useEffect(() => {
    function handleOutside(e) {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleOutside);
    return () => document.removeEventListener("mousedown", handleOutside);
  }, []);

  const toggleItem = (opt) => {
    if (selected.includes(opt)) {
      onChange(selected.filter((x) => x !== opt));
    } else {
      onChange([...selected, opt]);
    }
  };

  return (
    <div className="hud-field hud-multiselect-wrap" ref={wrapRef}>
      <label>{label}</label>
      <button
        type="button"
        className="hud-multiselect-trigger"
        onClick={() => setOpen((o) => !o)}
      >
        <div className="hud-chips">
          {selected.length === 0 ? (
            <span style={{ color: "var(--text-muted)" }}>{placeholder}</span>
          ) : (
            selected.map((item) => (
              <span key={item} className="hud-chip">
                {item}
                <X
                  size={12}
                  style={{ cursor: "pointer" }}
                  onClick={(e) => {
                    e.stopPropagation();
                    onChange(selected.filter((x) => x !== item));
                  }}
                />
              </span>
            ))
          )}
        </div>
        <ChevronDown size={15} style={{ flexShrink: 0, color: "var(--text-muted)" }} />
      </button>

      {open && (
        <div className="hud-dropdown-menu" role="listbox">
          {options.map((opt) => {
            const active = selected.includes(opt);
            return (
              <button
                key={opt}
                type="button"
                className={`hud-dropdown-option ${active ? "active" : ""}`}
                onClick={() => toggleItem(opt)}
              >
                <span>{opt}</span>
                {active && <Check size={14} />}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function FilterBar({ options, filters, onChange, onReset }) {
  const hasFilters =
    filters.insurance_types.length > 0 ||
    filters.claim_statuses.length > 0 ||
    (options.min_date && filters.start_date !== options.min_date) ||
    (options.max_date && filters.end_date !== options.max_date);

  return (
    <section className="hud-filters-grid" aria-label="Dashboard Filters">
      <MultiSelect
        label="Insurance Type"
        placeholder="All payers"
        options={options.insurance_types || []}
        selected={filters.insurance_types}
        onChange={(vals) => onChange({ ...filters, insurance_types: vals })}
      />

      <MultiSelect
        label="Claim Status"
        placeholder="All statuses"
        options={options.claim_statuses || []}
        selected={filters.claim_statuses}
        onChange={(vals) => onChange({ ...filters, claim_statuses: vals })}
      />

      <div className="hud-field">
        <label htmlFor="filter-start-date">Service Start Date</label>
        <input
          id="filter-start-date"
          name="start_date"
          type="date"
          className="hud-input"
          min={options.min_date || undefined}
          max={filters.end_date || options.max_date || undefined}
          value={filters.start_date || ""}
          onChange={(e) => onChange({ ...filters, start_date: e.target.value })}
        />
      </div>

      <div className="hud-field">
        <label htmlFor="filter-end-date">Service End Date</label>
        <input
          id="filter-end-date"
          name="end_date"
          type="date"
          className="hud-input"
          min={filters.start_date || options.min_date || undefined}
          max={options.max_date || undefined}
          value={filters.end_date || ""}
          onChange={(e) => onChange({ ...filters, end_date: e.target.value })}
        />
      </div>

      <button
        type="button"
        className="hud-btn"
        onClick={onReset}
        disabled={!hasFilters}
        style={{ opacity: hasFilters ? 1 : 0.55 }}
      >
        <RotateCcw size={14} />
        <span>Reset</span>
      </button>
    </section>
  );
}
