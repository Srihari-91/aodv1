import { useEffect, useRef, useState } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';

interface EventRateMonitorProps {
  events: { timestamp: string }[];
}

interface DataPoint {
  time: string;
  eps: number;
}

export default function EventRateMonitor({ events }: EventRateMonitorProps) {
  const [data, setData] = useState<DataPoint[]>([]);
  const eventsRef = useRef(events);
  eventsRef.current = events;

  useEffect(() => {
    // Initialize with empty data
    const initial: DataPoint[] = [];
    const now = Date.now();
    for (let i = 59; i >= 0; i--) {
      initial.push({
        time: new Date(now - i * 1000).toLocaleTimeString('en-US', {
          hour12: false,
          minute: '2-digit',
          second: '2-digit',
        }),
        eps: 0,
      });
    }
    setData(initial);

    const interval = setInterval(() => {
      const currentTime = Date.now();
      const oneSecAgo = currentTime - 1000;

      // Count events received in the last second
      const recentEvents = eventsRef.current.filter((e) => {
        try {
          const ts = new Date(e.timestamp).getTime();
          return ts >= oneSecAgo && ts <= currentTime;
        } catch {
          return false;
        }
      });

      const newPoint: DataPoint = {
        time: new Date(currentTime).toLocaleTimeString('en-US', {
          hour12: false,
          minute: '2-digit',
          second: '2-digit',
        }),
        eps: recentEvents.length,
      };

      setData((prev) => [...prev.slice(-59), newPoint]);
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // Calculate events per minute (sum of last 60 seconds)
  const epm = data.reduce((sum, d) => sum + d.eps, 0);
  const peakEps = Math.max(...data.map((d) => d.eps), 0);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-white font-semibold text-sm">Event Rate Monitor</h2>
          <p className="text-gray-500 text-xs mt-0.5">Real-time events per second</p>
        </div>
        <div className="flex items-center gap-4">
          <div className="text-right">
            <p className="text-xs text-gray-500">Events/min</p>
            <p className="text-lg font-bold text-cyan-400 font-mono tabular-nums">{epm}</p>
          </div>
          <div className="text-right">
            <p className="text-xs text-gray-500">Peak EPS</p>
            <p className="text-lg font-bold text-amber-400 font-mono tabular-nums">{peakEps}</p>
          </div>
        </div>
      </div>

      <div className="h-48">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="epsGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis
              dataKey="time"
              tick={{ fill: '#475569', fontSize: 10 }}
              tickLine={false}
              axisLine={{ stroke: '#1e293b' }}
              interval={14}
            />
            <YAxis
              tick={{ fill: '#475569', fontSize: 10 }}
              tickLine={false}
              axisLine={{ stroke: '#1e293b' }}
              allowDecimals={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1e293b',
                border: '1px solid #334155',
                borderRadius: '8px',
                fontSize: '12px',
                color: '#e2e8f0',
              }}
              labelStyle={{ color: '#94a3b8' }}
            />
            <Area
              type="monotone"
              dataKey="eps"
              stroke="#06b6d4"
              strokeWidth={2}
              fill="url(#epsGradient)"
              dot={false}
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
