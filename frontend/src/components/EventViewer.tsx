import { useEventStream } from '../hooks/useEventStream';

const SEVERITY_STYLES: Record<string, string> = {
    critical: 'bg-red-900 text-red-300 border-red-700',
    high: 'bg-orange-900 text-orange-300 border-orange-700',
    medium: 'bg-yellow-900 text-yellow-300 border-yellow-700',
    low: 'bg-blue-900 text-blue-300 border-blue-700',
    info: 'bg-gray-800 text-gray-400 border-gray-700',
};

export default function EventViewer() {
    const { events, connected } = useEventStream();

    return (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-white font-semibold">Live Event Stream</h2>
                <span className={`flex items-center gap-2 text-xs px-2 py-1 rounded-full border ${connected ? 'bg-green-900 text-green-400 border-green-700' : 'bg-gray-800 text-gray-500 border-gray-700'
                    }`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-green-400 animate-pulse' : 'bg-gray-500'}`} />
                    {connected ? 'Connected' : 'Reconnecting...'}
                </span>
            </div>

            <div className="space-y-2 max-h-96 overflow-y-auto">
                {events.length === 0 && (
                    <p className="text-gray-600 text-sm text-center py-8">
                        Waiting for events...
                    </p>
                )}
                {events.map((ev, i) => (
                    <div
                        key={`${ev.event_id}-${i}`}
                        className={`flex items-center gap-3 px-3 py-2 rounded-lg border text-xs font-mono
              ${SEVERITY_STYLES[ev.severity] || SEVERITY_STYLES.info}`}
                    >
                        <span className="opacity-60 shrink-0">
                            {new Date(ev.timestamp).toLocaleTimeString()}
                        </span>
                        <span className="uppercase tracking-wide shrink-0 w-16 text-center">
                            {ev.severity}
                        </span>
                        <span className="font-medium shrink-0">{ev.event_type}</span>
                        {ev.source_ip && (
                            <span className="opacity-60 ml-auto shrink-0">{ev.source_ip}</span>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}