import { LayoutDashboard } from "lucide-react";

export function Sidebar({ health }) {
  const dbOk = health?.database?.ok;
  const dbMsg = health?.database?.message || "Checking database...";
  const llmOk = health?.ollama?.ok;
  const llmMsg = health?.ollama?.message || "Checking Ollama...";

  return (
    <aside className="hud-sidebar">
      <div className="hud-sidebar-brand">
        <div className="hud-sidebar-title">
          <span style={{ color: "var(--accent)" }}>◈</span>
          <span>
            ZestClaims<span style={{ color: "var(--accent)" }}>.AI</span>
          </span>
        </div>
        <div className="hud-sidebar-sub">Healthcare RCM Intelligence</div>
      </div>

      <div>
        <div className="hud-side-label">Navigation</div>
        <div className="hud-nav-pill">
          <LayoutDashboard size={16} />
          <span>Overview Dashboard</span>
        </div>
      </div>

      <div>
        <div className="hud-side-label">System Telemetry</div>
        <div className="hud-telemetry-card">
          <div className="hud-telemetry-status">
            <span className={`hud-dot ${dbOk ? "green" : "red"}`} />
            <span>Database</span>
          </div>
          <div className="hud-telemetry-msg">DB: {dbMsg}</div>
        </div>

        <div className="hud-telemetry-card">
          <div className="hud-telemetry-status">
            <span className={`hud-dot ${llmOk ? "teal" : "amber"}`} />
            <span>Local LLM</span>
          </div>
          <div className="hud-telemetry-msg">LLM: {llmMsg}</div>
        </div>
      </div>
    </aside>
  );
}
