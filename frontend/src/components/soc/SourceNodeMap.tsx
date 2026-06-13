import { useMemo } from 'react';
import { LiveEvent } from '../../hooks/useEventStream';

interface SourceNodeMapProps { events: LiveEvent[]; }

const MAX_NODES = 10;
const CX = 200;
const CY = 160;
const RADIUS = 120;

export default function SourceNodeMap({ events }: SourceNodeMapProps) {
  const sourceIPs = useMemo(() => {
    const seen = new Map<string, number>();
    events.forEach((e) => {
      if (e.source_ip) seen.set(e.source_ip, (seen.get(e.source_ip) || 0) + 1);
    });
    return Array.from(seen.entries())
      .sort((a, b) => b[1] - a[1])
      .slice(0, MAX_NODES);
  }, [events]);

  const maxCount = Math.max(...sourceIPs.map(([, c]) => c), 1);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-white font-semibold text-sm">Active Source Map</h2>
          <p className="text-gray-500 text-xs mt-0.5">Source IPs connected to SOC</p>
        </div>
        <span className="text-xs text-gray-500 font-mono">{sourceIPs.length} sources</span>
      </div>
      <svg viewBox="0 0 400 320" className="w-full" style={{ minHeight: '200px' }}>
        <defs>
          <radialGradient id="socGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.3" />
            <stop offset="100%" stopColor="#06b6d4" stopOpacity="0" />
          </radialGradient>
          <filter id="nodeGlow">
            <feGaussianBlur stdDeviation="3" result="b" />
            <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>

        {/* Center SOC glow */}
        <circle cx={CX} cy={CY} r="60" fill="url(#socGlow)" />

        {/* Connection lines */}
        {sourceIPs.map(([ip], i) => {
          const angle = (2 * Math.PI * i) / Math.max(sourceIPs.length, 1) - Math.PI / 2;
          const nx = CX + RADIUS * Math.cos(angle);
          const ny = CY + RADIUS * Math.sin(angle);
          return (
            <line key={`line-${ip}`} x1={CX} y1={CY} x2={nx} y2={ny}
              stroke="#334155" strokeWidth="1" strokeDasharray="4 3" opacity="0.6" />
          );
        })}

        {/* Center SOC node */}
        <circle cx={CX} cy={CY} r="22" fill="#1e293b" stroke="#06b6d4" strokeWidth="2" />
        <text x={CX} y={CY + 1} textAnchor="middle" dominantBaseline="middle"
          fill="#06b6d4" fontSize="10" fontWeight="bold" fontFamily="Inter, sans-serif">SOC</text>

        {/* Source IP nodes */}
        {sourceIPs.map(([ip, count], i) => {
          const angle = (2 * Math.PI * i) / Math.max(sourceIPs.length, 1) - Math.PI / 2;
          const nx = CX + RADIUS * Math.cos(angle);
          const ny = CY + RADIUS * Math.sin(angle);
          const intensity = count / maxCount;
          const r = 10 + intensity * 8;
          const color = intensity > 0.7 ? '#ef4444' : intensity > 0.4 ? '#f59e0b' : '#06b6d4';

          return (
            <g key={ip}>
              {/* Pulse ring for active nodes */}
              {intensity > 0.3 && (
                <circle cx={nx} cy={ny} r={r} fill="none" stroke={color} strokeWidth="1" opacity="0.3">
                  <animate attributeName="r" from={String(r)} to={String(r + 15)} dur="2s" repeatCount="indefinite" />
                  <animate attributeName="opacity" from="0.4" to="0" dur="2s" repeatCount="indefinite" />
                </circle>
              )}
              <circle cx={nx} cy={ny} r={r} fill={color} opacity="0.2" />
              <circle cx={nx} cy={ny} r={r * 0.6} fill={color} opacity="0.6" filter="url(#nodeGlow)" />
              <text x={nx} y={ny + r + 12} textAnchor="middle" fill="#94a3b8" fontSize="8"
                fontFamily="JetBrains Mono, monospace">{ip}</text>
              <text x={nx} y={ny + 3} textAnchor="middle" fill="white" fontSize="8"
                fontFamily="JetBrains Mono, monospace" fontWeight="600">{count}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
