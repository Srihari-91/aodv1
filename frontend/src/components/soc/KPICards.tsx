import { useEffect, useRef, useState } from 'react';

interface KPICardsProps {
  totalEvents: number;
  totalAlerts: number;
  criticalAlerts: number;
  activeSourceIPs: number;
}

interface CardDef {
  label: string;
  value: number;
  icon: string;
  color: string;
  glowClass: string;
  borderColor: string;
}

function AnimatedCounter({ value }: { value: number }) {
  const [display, setDisplay] = useState(0);
  const prevValue = useRef(0);
  const rafRef = useRef<number>(0);

  useEffect(() => {
    const start = prevValue.current;
    const end = value;
    const duration = 600;
    const startTime = performance.now();

    const animate = (currentTime: number) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay(Math.floor(start + (end - start) * eased));

      if (progress < 1) {
        rafRef.current = requestAnimationFrame(animate);
      } else {
        prevValue.current = end;
      }
    };

    rafRef.current = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(rafRef.current);
  }, [value]);

  return <span className="tabular-nums">{display.toLocaleString()}</span>;
}

export default function KPICards({
  totalEvents,
  totalAlerts,
  criticalAlerts,
  activeSourceIPs,
}: KPICardsProps) {
  const cards: CardDef[] = [
    {
      label: 'Total Events',
      value: totalEvents,
      icon: '⚡',
      color: 'text-cyan-400',
      glowClass: 'soc-glow-cyan',
      borderColor: 'border-cyan-500/20',
    },
    {
      label: 'Total Alerts',
      value: totalAlerts,
      icon: '🔔',
      color: 'text-amber-400',
      glowClass: 'soc-glow-amber',
      borderColor: 'border-amber-500/20',
    },
    {
      label: 'Critical Alerts',
      value: criticalAlerts,
      icon: '🚨',
      color: 'text-red-400',
      glowClass: 'soc-glow-red',
      borderColor: 'border-red-500/20',
    },
    {
      label: 'Active Source IPs',
      value: activeSourceIPs,
      icon: '🌐',
      color: 'text-emerald-400',
      glowClass: 'soc-glow-emerald',
      borderColor: 'border-emerald-500/20',
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => (
        <div
          key={card.label}
          className={`soc-card-elevated p-5 ${card.borderColor} transition-all duration-300 hover:${card.glowClass} group`}
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-gray-400 text-xs font-medium uppercase tracking-wider">
              {card.label}
            </span>
            <span className="text-lg">{card.icon}</span>
          </div>
          <p className={`text-3xl font-bold ${card.color} transition-transform`}>
            <AnimatedCounter value={card.value} />
          </p>
          <div className={`mt-3 h-0.5 rounded-full bg-gradient-to-r ${
            card.label === 'Total Events' ? 'from-cyan-500/60 to-cyan-500/0' :
            card.label === 'Total Alerts' ? 'from-amber-500/60 to-amber-500/0' :
            card.label === 'Critical Alerts' ? 'from-red-500/60 to-red-500/0' :
            'from-emerald-500/60 to-emerald-500/0'
          }`} />
        </div>
      ))}
    </div>
  );
}
