import { useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { LiveEvent } from '../../hooks/useEventStream';

interface EventDistributionProps { events: LiveEvent[]; }

const TYPE_COLORS: Record<string, string> = {
  'network.flow': '#06b6d4',
  'network.http': '#3b82f6',
  'scan.port': '#f59e0b',
  'scan.service': '#eab308',
  'exploit.web_probe': '#ef4444',
  'exploit.sqli': '#dc2626',
  'auth.login_failed': '#f97316',
  'auth.brute_force': '#ea580c',
  'data.exfil': '#a855f7',
  'access.privilege_esc': '#8b5cf6',
  'phishing.click': '#ec4899',
  'phishing.cred_submit': '#db2777',
};

const DEFAULT_COLOR = '#64748b';

export default function EventDistribution({ events }: EventDistributionProps) {
  const distribution = useMemo(() => {
    const counts = new Map<string, number>();
    events.forEach((e) => {
      if (e.event_type) counts.set(e.event_type, (counts.get(e.event_type) || 0) + 1);
    });
    return Array.from(counts.entries())
      .map(([type, count]) => ({ type, count }))
      .sort((a, b) => b.count - a.count);
  }, [events]);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-white font-semibold text-sm">Event Distribution</h2>
          <p className="text-gray-500 text-xs mt-0.5">Breakdown by event type</p>
        </div>
        <span className="text-xs text-gray-500 font-mono">{distribution.length} types</span>
      </div>

      {distribution.length === 0 ? (
        <div className="text-center py-12"><p className="text-gray-600 text-sm">Waiting for events...</p></div>
      ) : (
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={distribution} layout="vertical" margin={{ top: 0, right: 20, left: 10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
              <XAxis type="number" tick={{ fill: '#475569', fontSize: 10 }} tickLine={false} axisLine={{ stroke: '#1e293b' }} />
              <YAxis type="category" dataKey="type" tick={{ fill: '#94a3b8', fontSize: 10 }} tickLine={false} axisLine={false} width={120} />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', fontSize: '12px', color: '#e2e8f0' }}
                cursor={{ fill: 'rgba(6, 182, 212, 0.05)' }}
              />
              <Bar dataKey="count" radius={[0, 4, 4, 0]} maxBarSize={20}>
                {distribution.map((entry) => (
                  <Cell key={entry.type} fill={TYPE_COLORS[entry.type] || DEFAULT_COLOR} fillOpacity={0.8} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
