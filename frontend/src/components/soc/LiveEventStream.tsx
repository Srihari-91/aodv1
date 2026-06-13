import { useRef, useEffect, useState } from 'react';
import { LiveEvent } from '../../hooks/useEventStream';

interface LiveEventStreamProps { events: LiveEvent[]; connected: boolean; }

const SEV_COLORS: Record<string, string> = {
  critical: 'text-red-400 bg-red-500/10',
  high: 'text-orange-400 bg-orange-500/10',
  medium: 'text-yellow-400 bg-yellow-500/10',
  low: 'text-blue-400 bg-blue-500/10',
  info: 'text-slate-400 bg-slate-500/10',
};

export default function LiveEventStream({ events, connected }: LiveEventStreamProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [autoScroll, setAutoScroll] = useState(true);

  useEffect(() => {
    if (autoScroll && containerRef.current) {
      containerRef.current.scrollTop = 0;
    }
  }, [events, autoScroll]);

  const handleScroll = () => {
    if (!containerRef.current) return;
    setAutoScroll(containerRef.current.scrollTop < 10);
  };

  const display = events.slice(0, 100);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div>
            <h2 className="text-white font-semibold text-sm">Live Event Stream</h2>
            <p className="text-gray-500 text-xs mt-0.5">Raw telemetry console</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {!autoScroll && (
            <button onClick={() => setAutoScroll(true)}
              className="text-xs text-cyan-400 hover:text-cyan-300 transition-colors">
              ↑ Resume auto-scroll
            </button>
          )}
          <span className={`flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full border ${connected ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' : 'bg-gray-800 text-gray-500 border-gray-700'}`}>
            <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-emerald-400 animate-pulse' : 'bg-gray-500'}`} />
            {connected ? 'Connected' : 'Reconnecting'}
          </span>
        </div>
      </div>

      <div ref={containerRef} onScroll={handleScroll}
        className="max-h-80 overflow-y-auto font-mono text-xs space-y-0.5 bg-soc-bg/50 rounded-lg p-3 border border-soc-border">
        {display.length === 0 && (
          <p className="text-gray-600 text-center py-8">Waiting for telemetry...</p>
        )}
        {display.map((ev, i) => (
          <div key={`${ev.event_id}-${i}`}
            className={`flex items-center gap-3 px-2 py-1.5 rounded hover:bg-white/[0.02] transition-colors ${i === 0 ? 'animate-fade-in' : ''}`}>
            <span className="text-gray-600 w-16 shrink-0 tabular-nums">
              {(() => { try { return new Date(ev.timestamp).toLocaleTimeString('en-US', { hour12: false }); } catch { return '--:--:--'; } })()}
            </span>
            <span className={`w-14 shrink-0 text-center text-[10px] px-1 py-0.5 rounded font-semibold uppercase ${SEV_COLORS[ev.severity] || SEV_COLORS.info}`}>
              {ev.severity}
            </span>
            <span className="text-gray-300 shrink-0 min-w-[140px]">{ev.event_type}</span>
            <span className="text-gray-500 ml-auto shrink-0">{ev.source_ip}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
