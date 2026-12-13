import { ArrowUpRight } from "lucide-react";

function SparklineSvg({ values, color, kind = "area", uid }) {
  const pts = values && values.length > 0 ? values.map(Number) : [0, 0];
  const safePts = pts.length === 1 ? [pts[0], pts[0]] : pts;
  const w = 240;
  const h = 48;
  const padY = 4;
  const minVal = Math.min(...safePts);
  const maxVal = Math.max(...safePts);
  const span = maxVal > minVal ? maxVal - minVal : 1;

  if (kind === "bars") {
    const step = w / safePts.length;
    const barW = Math.max(3, step * 0.62);
    return (
      <svg viewBox={`0 0 ${w} ${h}`} width="100%" height="48" preserveAspectRatio="none">
        {safePts.map((val, idx) => {
          const norm = maxVal > minVal ? (val - minVal) / span : 0.5;
          const bh = Math.max(4, norm * (h - 8));
          const x = idx * step + (step - barW) / 2;
          const y = h - bh;
          return (
            <rect
              key={idx}
              x={x.toFixed(1)}
              y={y.toFixed(1)}
              width={barW.toFixed(1)}
              height={bh.toFixed(1)}
              rx="1.5"
              fill={color}
              fillOpacity={(0.45 + 0.55 * norm).toFixed(2)}
            />
          );
        })}
      </svg>
    );
  }

  const coords = safePts.map((val, idx) => {
    const x = (idx / (safePts.length - 1)) * w;
    const norm = maxVal > minVal ? (val - minVal) / span : 0.5;
    const y = h - padY - norm * (h - 2 * padY);
    return [x, y];
  });

  const linePath = coords
    .map(([x, y], idx) => `${idx === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`)
    .join(" ");

  if (kind === "line") {
    return (
      <svg viewBox={`0 0 ${w} ${h}`} width="100%" height="48" preserveAspectRatio="none">
        <path d={linePath} fill="none" stroke={color} strokeWidth="1.9" strokeLinecap="round" />
      </svg>
    );
  }

  const areaPath = `M0,${h} ${coords
    .map(([x, y]) => `L${x.toFixed(1)},${y.toFixed(1)}`)
    .join(" ")} L${w},${h} Z`;
  const gradId = `spark-${uid}`;

  return (
    <svg viewBox={`0 0 ${w} ${h}`} width="100%" height="48" preserveAspectRatio="none">
      <defs>
        <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity={kind === "filled" ? "0.75" : "0.28"} />
          <stop offset="100%" stopColor={color} stopOpacity="0.03" />
        </linearGradient>
      </defs>
      <path d={areaPath} fill={`url(#${gradId})`} />
      <path d={linePath} fill="none" stroke={color} strokeWidth="1.9" strokeLinecap="round" />
    </svg>
  );
}

export function KpiCard({ label, value, delta, warn = false, sparkValues, kind, uid }) {
  const color = warn ? "var(--warn)" : "var(--accent)";
  return (
    <div className="hud-card hud-kpi-card">
      <div className="hud-kpi-head">
        <span className="hud-kpi-label">{label}</span>
        <ArrowUpRight size={14} style={{ color: "var(--text-muted)" }} />
      </div>
      <div className="hud-kpi-metric">
        <span className="hud-kpi-value">{value}</span>
        <span className={`hud-kpi-delta ${warn ? "warn" : ""}`}>{delta}</span>
      </div>
      <SparklineSvg values={sparkValues} color={color} kind={kind} uid={uid} />
    </div>
  );
}
