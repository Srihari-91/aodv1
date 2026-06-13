import { useEffect, useState, useCallback } from 'react';
import client from '../../api/client';
import { LiveAlert } from '../../hooks/useAlertStream';

const TACTICS = [
  'Reconnaissance', 'Resource Development', 'Initial Access', 'Execution',
  'Persistence', 'Privilege Escalation', 'Defense Evasion', 'Credential Access',
  'Discovery', 'Lateral Movement', 'Collection', 'Command and Control',
  'Exfiltration', 'Impact',
];

interface MitreHeatmapProps { alerts: LiveAlert[]; }

export default function MitreHeatmap({ alerts }: MitreHeatmapProps) {
  const [tacticCounts, setTacticCounts] = useState<Record<string, number>>({});

  const fetchStats = useCallback(async () => {
    try {
      const res = await client.get('/alerts/stats');
      if (res.data?.by_mitre_tactic) setTacticCounts(res.data.by_mitre_tactic);
    } catch { /* retry on next interval */ }
  }, []);

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 30000);
    return () => clearInterval(interval);
  }, [fetchStats]);

  const liveCounts: Record<string, number> = {};
  alerts.forEach((a) => {
    if (a.mitre_tactic) liveCounts[a.mitre_tactic] = (liveCounts[a.mitre_tactic] || 0) + 1;
  });

  const merged: Record<string, number> = { ...tacticCounts };
  Object.entries(liveCounts).forEach(([t, c]) => { merged[t] = Math.max(merged[t] || 0, c); });
  const maxCount = Math.max(...Object.values(merged), 1);

  const barColor = (count: number) => {
    if (count === 0) return 'bg-slate-800/50';
    const r = count / maxCount;
    if (r > 0.75) return 'bg-red-500/70';
    if (r > 0.5) return 'bg-orange-500/60';
    if (r > 0.25) return 'bg-amber-500/50';
    return 'bg-cyan-500/40';
  };

  const textColor = (count: number) => {
    if (count === 0) return 'text-gray-600';
    const r = count / maxCount;
    if (r > 0.75) return 'text-red-300';
    if (r > 0.5) return 'text-orange-300';
    if (r > 0.25) return 'text-amber-300';
    return 'text-cyan-300';
  };

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-white font-semibold text-sm">MITRE ATT&CK Coverage</h2>
          <p className="text-gray-500 text-xs mt-0.5">Detection heatmap by tactic</p>
        </div>
        <span className="text-xs text-gray-500 font-mono">
          {Object.values(merged).reduce((a, b) => a + b, 0)} detections
        </span>
      </div>
      <div className="space-y-1.5">
        {TACTICS.map((tactic) => {
          const count = merged[tactic] || 0;
          const widthPct = count > 0 ? Math.max((count / maxCount) * 100, 8) : 0;
          return (
            <div key={tactic} className="flex items-center gap-3 group">
              <span className="text-xs text-gray-400 w-36 shrink-0 truncate group-hover:text-gray-200 transition-colors">{tactic}</span>
              <div className="flex-1 h-5 bg-slate-800/40 rounded overflow-hidden">
                <div className={`h-full rounded transition-all duration-700 ease-out ${barColor(count)}`} style={{ width: `${widthPct}%` }} />
              </div>
              <span className={`text-xs font-mono w-8 text-right tabular-nums ${textColor(count)}`}>{count}</span>
            </div>
          );
        })}
      </div>
      <div className="flex items-center gap-4 mt-4 pt-3 border-t border-soc-border">
        <span className="text-xs text-gray-600">Intensity:</span>
        {[{ l: 'Low', c: 'bg-cyan-500/40' }, { l: 'Med', c: 'bg-amber-500/50' }, { l: 'High', c: 'bg-orange-500/60' }, { l: 'Crit', c: 'bg-red-500/70' }].map((x) => (
          <div key={x.l} className="flex items-center gap-1"><div className={`w-3 h-3 rounded-sm ${x.c}`} /><span className="text-xs text-gray-500">{x.l}</span></div>
        ))}
      </div>
    </div>
  );
}
