"use client";

import type { SearchDailyPoint } from "@/types";

// Self-contained stacked bar chart (no chart library). Each day shows total
// searches split into answered (accent) and no-answer (amber). Colors come
// from CSS variables so the chart adapts to light/dark automatically.
export default function SearchActivityChart({
  data,
}: {
  data: SearchDailyPoint[];
}) {
  const W = 640;
  const H = 180;
  const padB = 22;
  const padT = 10;
  const n = data.length || 1;
  const step = W / n;
  const barW = Math.min(26, step * 0.6);
  const maxTotal = Math.max(1, ...data.map((d) => d.total));
  const plotH = H - padB - padT;
  const hasData = data.some((d) => d.total > 0);

  return (
    <div>
      <div className="mb-3 flex items-center gap-4 text-xs text-muted">
        <span className="flex items-center gap-1.5">
          <span
            className="inline-block h-2.5 w-2.5 rounded-sm"
            style={{ background: "rgb(var(--chart-primary))" }}
          />
          Answered
        </span>
        <span className="flex items-center gap-1.5">
          <span
            className="inline-block h-2.5 w-2.5 rounded-sm"
            style={{ background: "rgb(var(--chart-noanswer))" }}
          />
          No answer
        </span>
      </div>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="h-44 w-full"
        preserveAspectRatio="none"
        role="img"
        aria-label="Daily search volume over the last 14 days"
      >
        <line
          x1="0"
          y1={padT + plotH}
          x2={W}
          y2={padT + plotH}
          stroke="rgb(var(--border))"
          strokeWidth="1"
        />
        {data.map((d, i) => {
          const cx = i * step + step / 2;
          const x = cx - barW / 2;
          const answeredH = plotH * (d.answered / maxTotal);
          const noAnsH = plotH * ((d.total - d.answered) / maxTotal);
          const answeredY = padT + plotH - answeredH;
          const noAnsY = answeredY - noAnsH;
          const day = new Date(d.day).getDate();
          return (
            <g key={d.day}>
              {noAnsH > 0 && (
                <rect
                  x={x}
                  y={noAnsY}
                  width={barW}
                  height={noAnsH}
                  rx="2"
                  fill="rgb(var(--chart-noanswer))"
                />
              )}
              {answeredH > 0 && (
                <rect
                  x={x}
                  y={answeredY}
                  width={barW}
                  height={answeredH}
                  rx="2"
                  fill="rgb(var(--chart-primary))"
                />
              )}
              {d.total === 0 && (
                <rect
                  x={x}
                  y={padT + plotH - 2}
                  width={barW}
                  height={2}
                  rx="1"
                  fill="rgb(var(--border))"
                />
              )}
              {(i % 2 === 0 || i === n - 1) && (
                <text
                  x={cx}
                  y={H - 6}
                  textAnchor="middle"
                  fill="rgb(var(--faint))"
                  style={{ fontSize: 10 }}
                >
                  {day}
                </text>
              )}
            </g>
          );
        })}
      </svg>
      {!hasData && (
        <p className="mt-2 text-center text-xs text-faint">
          No searches recorded in the last 14 days.
        </p>
      )}
    </div>
  );
}
