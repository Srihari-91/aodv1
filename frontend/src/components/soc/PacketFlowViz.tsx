import { useEffect, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface PacketFlowVizProps {
  lastEventTimestamp: string | null;
  eventCount: number;
}

interface Packet {
  id: number;
  startTime: number;
}

const NODES = [
  { id: 'kali', label: 'Kali Attacker', x: 60, icon: '💀' },
  { id: 'victim', label: 'Victim VM', x: 220, icon: '🖥️' },
  { id: 'suricata', label: 'Suricata IDS', x: 380, icon: '🛡️' },
  { id: 'detection', label: 'Detection Engine', x: 540, icon: '⚙️' },
  { id: 'soc', label: 'SOC Dashboard', x: 700, icon: '📊' },
];

const NODE_Y = 70;

export default function PacketFlowViz({ lastEventTimestamp, eventCount }: PacketFlowVizProps) {
  const [packets, setPackets] = useState<Packet[]>([]);
  const counterRef = useRef(0);
  const prevTimestampRef = useRef<string | null>(null);

  useEffect(() => {
    if (lastEventTimestamp && lastEventTimestamp !== prevTimestampRef.current) {
      prevTimestampRef.current = lastEventTimestamp;
      counterRef.current += 1;
      const newPacket: Packet = { id: counterRef.current, startTime: Date.now() };
      setPackets((prev) => [...prev, newPacket].slice(-6));

      // Auto-remove after animation completes
      setTimeout(() => {
        setPackets((prev) => prev.filter((p) => p.id !== newPacket.id));
      }, 2000);
    }
  }, [lastEventTimestamp]);

  return (
    <div className="soc-card-elevated p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-white font-semibold text-sm">Telemetry Pipeline</h2>
          <p className="text-gray-500 text-xs mt-0.5">Real-time packet flow visualization</p>
        </div>
        <span className="text-xs text-gray-500 font-mono tabular-nums">
          {eventCount} events processed
        </span>
      </div>

      <svg
        viewBox="0 0 760 140"
        className="w-full"
        style={{ minHeight: '120px' }}
      >
        <defs>
          <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.6" />
            <stop offset="50%" stopColor="#3b82f6" stopOpacity="0.4" />
            <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.6" />
          </linearGradient>
          <linearGradient id="packetGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#06b6d4" />
            <stop offset="100%" stopColor="#3b82f6" />
          </linearGradient>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <filter id="packetGlow">
            <feGaussianBlur stdDeviation="4" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        {/* Connection lines */}
        {NODES.slice(0, -1).map((node, i) => (
          <line
            key={`line-${i}`}
            x1={node.x + 30}
            y1={NODE_Y}
            x2={NODES[i + 1].x - 10}
            y2={NODE_Y}
            stroke="url(#lineGrad)"
            strokeWidth="2"
            strokeDasharray="6 4"
            opacity="0.5"
          />
        ))}

        {/* Nodes */}
        {NODES.map((node) => (
          <g key={node.id}>
            {/* Node background */}
            <rect
              x={node.x - 20}
              y={NODE_Y - 20}
              width="60"
              height="40"
              rx="8"
              fill="#1e293b"
              stroke="#334155"
              strokeWidth="1"
            />
            {/* Icon */}
            <text
              x={node.x + 10}
              y={NODE_Y + 5}
              textAnchor="middle"
              fontSize="16"
            >
              {node.icon}
            </text>
            {/* Label */}
            <text
              x={node.x + 10}
              y={NODE_Y + 38}
              textAnchor="middle"
              fill="#94a3b8"
              fontSize="9"
              fontFamily="Inter, sans-serif"
              fontWeight="500"
            >
              {node.label}
            </text>
          </g>
        ))}

        {/* Animated packets */}
        <AnimatePresence>
          {packets.map((packet) => (
            <motion.circle
              key={packet.id}
              cx={NODES[0].x}
              cy={NODE_Y}
              r="5"
              fill="url(#packetGrad)"
              filter="url(#packetGlow)"
              initial={{ cx: NODES[0].x + 10, opacity: 0 }}
              animate={{
                cx: [
                  NODES[0].x + 10,
                  NODES[1].x + 10,
                  NODES[2].x + 10,
                  NODES[3].x + 10,
                  NODES[4].x + 10,
                ],
                opacity: [0, 1, 1, 1, 0],
              }}
              transition={{
                duration: 1.8,
                ease: 'easeInOut',
                times: [0, 0.25, 0.5, 0.75, 1],
              }}
              exit={{ opacity: 0 }}
            />
          ))}
        </AnimatePresence>
      </svg>
    </div>
  );
}
