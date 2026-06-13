import { motion, AnimatePresence } from 'framer-motion';
import { LiveAlert } from '../../hooks/useAlertStream';

interface AlertCommandCenterProps { alerts: LiveAlert[]; connected: boolean; }

const SEV_BADGE: Record<string, string> = {
  critical: 'bg-red-500/20 text-red-400 border border-red-500/30',
  high: 'bg-orange-500/20 text-orange-400 border border-orange-500/30',
  medium: 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30',
  low: 'bg-blue-500/20 text-blue-400 border border-blue-500/30',
  info: 'bg-slate-500/20 text-slate-400 border border-slate-500/30',
};

const SEV_ROW: Record<string, string> = {
  critical: 'border-l-red-500 bg-red-500/5',
  high: 'border-l-orange-500 bg-orange-500/5',
  medium: 'border-l-yellow-500 bg-yellow-500/5',
  low: 'border-l-blue-500 bg-blue-500/5',
  info: 'border-l-slate-600 bg-slate-500/5',
};

function formatTime(ts: string): string {
  try { return new Date(ts).toLocaleTimeString('en-US', { hour12: false }); }
  catch { return ts; }
}

function riskBar(score: number | string | undefined): { width: string; color: string } {
  const s = parseFloat(String(score ?? 0));
  const pct = Math.min(Math.max(s, 0), 100);
  let color = 'bg-blue-500';
  if (pct >= 80) color = 'bg-red-500';
  else if (pct >= 60) color = 'bg-orange-500';
  else if (pct >= 40) color = 'bg-yellow-500';
  return { width: `${pct}%`, color };
}

export default function AlertCommandCenter({ alerts, connected }: AlertCommandCenterProps) {
  const display = alerts.slice(0, 50);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div>
            <h2 className="text-white font-semibold text-sm">Alert Command Center</h2>
            <p className="text-gray-500 text-xs mt-0.5">IDS detections — real-time feed</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-gray-500 text-xs font-mono tabular-nums">{alerts.length} alerts</span>
          <span className={`flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full border ${connected ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' : 'bg-gray-800 text-gray-500 border-gray-700'}`}>
            <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-emerald-400 animate-pulse' : 'bg-gray-500'}`} />
            {connected ? 'Live' : 'Offline'}
          </span>
        </div>
      </div>

      {/* Column Headers */}
      <div className="grid grid-cols-12 gap-2 px-4 py-2 text-xs text-gray-500 font-medium uppercase tracking-wider border-b border-soc-border mb-2">
        <div className="col-span-1">Sev</div>
        <div className="col-span-2">Alert Type</div>
        <div className="col-span-2">Risk</div>
        <div className="col-span-1">Source IP</div>
        <div className="col-span-2">MITRE</div>
        <div className="col-span-2">Kill Chain</div>
        <div className="col-span-2">Time</div>
      </div>

      <div className="max-h-[420px] overflow-y-auto space-y-1 pr-1">
        {display.length === 0 && (
          <div className="text-center py-16">
            <p className="text-gray-600 text-sm">Awaiting detections...</p>
            <p className="text-gray-700 text-xs mt-1">Alerts appear when the detection pipeline fires</p>
          </div>
        )}
        <AnimatePresence initial={false}>
          {display.map((a, i) => {
            const risk = riskBar(a.risk_score);
            return (
              <motion.div
                key={`${a.alert_id || a.id || i}-${i}`}
                initial={{ opacity: 0, x: -20, height: 0 }}
                animate={{ opacity: 1, x: 0, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.3, ease: 'easeOut' }}
                className={`grid grid-cols-12 gap-2 items-center px-4 py-2.5 rounded-lg border-l-2 ${SEV_ROW[a.severity] || SEV_ROW.info}`}
              >
                <div className="col-span-1">
                  <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold uppercase ${SEV_BADGE[a.severity] || SEV_BADGE.info}`}>
                    {a.severity?.slice(0, 4)}
                  </span>
                </div>
                <div className="col-span-2 text-xs text-gray-200 truncate font-medium">{a.alert_type || 'Unknown'}</div>
                <div className="col-span-2">
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                      <div className={`h-full rounded-full ${risk.color}`} style={{ width: risk.width }} />
                    </div>
                    <span className="text-[10px] text-gray-400 font-mono w-6 text-right">{parseFloat(String(a.risk_score ?? 0)).toFixed(0)}</span>
                  </div>
                </div>
                <div className="col-span-1 text-xs text-gray-400 font-mono truncate">{a.source_ip}</div>
                <div className="col-span-2 text-xs text-purple-400 truncate">{a.mitre_tactic}{a.mitre_technique ? ` → ${a.mitre_technique}` : ''}</div>
                <div className="col-span-2 text-xs text-cyan-400/70 truncate">{a.kill_chain || '—'}</div>
                <div className="col-span-2 text-xs text-gray-500 font-mono tabular-nums">{formatTime(a.timestamp || '')}</div>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
