import { useEffect, useState } from 'react';

interface SOCHeaderProps {
  eventsConnected: boolean;
  alertsConnected: boolean;
}

export default function SOCHeader({ eventsConnected, alertsConnected }: SOCHeaderProps) {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const interval = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);

  const wsConnected = eventsConnected || alertsConnected;

  const statuses = [
    { label: 'Telemetry', online: eventsConnected },
    { label: 'Detection Pipeline', online: alertsConnected },
    { label: 'WebSocket', online: wsConnected },
  ];

  return (
    <header className="relative border-b border-soc-border bg-soc-card/80 backdrop-blur-sm">
      <div className="absolute inset-0 bg-gradient-to-r from-cyan-500/5 via-transparent to-blue-500/5" />
      <div className="relative px-8 py-5 flex items-center justify-between">
        {/* Left — Title */}
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            <span className="text-gradient-cyan">Adaptive Cyber Range</span>
          </h1>
          <p className="text-sm text-gray-400 mt-0.5 font-medium tracking-wide uppercase">
            Security Operations Center
          </p>
        </div>

        {/* Right — Status + Clock */}
        <div className="flex items-center gap-6">
          {/* System Status LEDs */}
          <div className="flex items-center gap-4">
            {statuses.map((s) => (
              <div key={s.label} className="flex items-center gap-2">
                <div className="relative">
                  <span
                    className={`status-led ${s.online ? 'status-led-online' : 'status-led-offline'}`}
                  />
                  {s.online && (
                    <span className="absolute inset-0 w-2 h-2 rounded-full bg-emerald-400 animate-pulse-ring" />
                  )}
                </div>
                <span className={`text-xs font-medium ${s.online ? 'text-gray-300' : 'text-gray-600'}`}>
                  {s.label}
                </span>
              </div>
            ))}
          </div>

          {/* Divider */}
          <div className="w-px h-8 bg-soc-border" />

          {/* Clock */}
          <div className="text-right">
            <p className="text-sm font-mono text-gray-300 tabular-nums">
              {time.toLocaleTimeString('en-US', { hour12: false })}
            </p>
            <p className="text-xs text-gray-500 font-mono">
              {time.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
            </p>
          </div>
        </div>
      </div>
    </header>
  );
}
