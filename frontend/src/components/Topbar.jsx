import { Moon, Sun } from "lucide-react";

export function Topbar({ darkMode, onToggleDarkMode, health }) {
  const dbOk = health?.database?.ok;
  const llmOk = health?.ollama?.ok;
  const backend = (health?.backend || "SQLITE").toUpperCase();
  const model = health?.model || "Ollama";

  return (
    <header className="hud-card hud-topbar">
      <div className="hud-brand-row">
        <div className="hud-brand-hex">◈</div>
        <div>
          <div className="hud-brand-title">
            ZestClaims AI <span className="hud-brand-accent">/ Overview Dashboard</span>
          </div>
          <div className="hud-brand-sub">
            Enterprise Healthcare Revenue Cycle Telemetry &amp; Local Text-to-SQL
          </div>
        </div>
      </div>

      <div className="hud-topbar-right">
        <span className="hud-pill">
          <span className={`hud-dot ${dbOk ? "green" : "red"}`} />
          {backend}
        </span>
        <span className="hud-pill">
          <span className={`hud-dot ${llmOk ? "teal" : "amber"}`} />
          {model}
        </span>
        <span className="hud-pill">{darkMode ? "DARK HUD" : "LIGHT HUD"}</span>
        <button
          type="button"
          className="hud-theme-btn"
          onClick={onToggleDarkMode}
          aria-label="Toggle dark mode"
        >
          {darkMode ? <Sun size={15} /> : <Moon size={15} />}
          <span>{darkMode ? "Light Mode" : "Dark Mode"}</span>
        </button>
      </div>
    </header>
  );
}
