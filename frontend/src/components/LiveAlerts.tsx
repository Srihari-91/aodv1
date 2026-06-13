import { useAlertStream } from '../hooks/useAlertStream';

const SEV: Record<string, string> = {
    critical: 'border-l-red-500 bg-red-950/40',
    high: 'border-l-orange-500 bg-orange-950/40',
    medium: 'border-l-yellow-500 bg-yellow-950/40',
    low: 'border-l-blue-500 bg-blue-950/40',
    info: 'border-l-gray-600 bg-gray-900',
};

const SEV_BADGE: Record<string, string> = {
    critical: 'bg-red-900 text-red-300',
    high: 'bg-orange-900 text-orange-300',
    medium: 'bg-yellow-900 text-yellow-300',
    low: 'bg-blue-900 text-blue-300',
    info: 'bg-gray-800 text-gray-400',
};

export default function LiveAlerts() {
    const { alerts, connected } = useAlertStream();

    return (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
            <div className="flex items-center justify-between mb-4">
                <div>
                    <h2 className="text-white font-semibold">Live Alerts</h2>
                    <p className="text-gray-500 text-xs mt-0.5">IDS detections in real time</p>
                </div>
                <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-xs">{alerts.length} alerts</span>
                    <span className={`flex items-center gap-1.5 text-xs px-2 py-1 rounded-full border ${connected
                        ? 'bg-green-900/50 text-green-400 border-green-800'
                        : 'bg-gray-800 text-gray-500 border-gray-700'
                        }`}>
                        <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-green-400 animate-pulse' : 'bg-gray-500'}`} />
                        {connected ? 'Live' : 'Offline'}
                    </span>
                </div>
            </div>

            <div className="space-y-2 max-h-[500px] overflow-y-auto pr-1">
                {alerts.length === 0 && (
                    <div className="text-center py-12">
                        <p className="text-gray-600 text-sm">No alerts yet</p>
                        <p className="text-gray-700 text-xs mt-1">Launch a simulation to trigger detections</p>
                    </div>
                )}

                {alerts.map((a, i) => (
                    <div
                        key={`${a.alert_id}-${i}`}
                        className={`border-l-2 rounded-r-lg px-4 py-3 ${SEV[a.severity] || SEV.info}`}
                    >
                        <div className="flex items-start justify-between gap-3">
                            <div className="min-w-0">
                                <div className="flex items-center gap-2 mb-1">
                                    <span className={`text-xs px-1.5 py-0.5 rounded font-medium uppercase tracking-wide ${SEV_BADGE[a.severity]}`}>
                                        {a.severity}
                                    </span>
                                    <span className="text-white text-sm font-medium truncate">
                                        {a.alert_type}
                                    </span>
                                </div>
                                <p className="text-gray-400 text-xs leading-relaxed">{a.description}</p>
                                <div className="flex items-center gap-3 mt-2 flex-wrap">
                                    {a.kill_chain && (
                                        <span className="text-purple-400 text-xs">⚔ {a.kill_chain}</span>
                                    )}
                                    {a.mitre_tactic && (
                                        <span className="text-blue-400 text-xs">🛡 {a.mitre_tactic}</span>
                                    )}
                                    {a.source_ip && (
                                        <span className="text-gray-500 text-xs font-mono">{a.source_ip}</span>
                                    )}
                                    <span className="text-gray-600 text-xs ml-auto">
                                        {parseFloat(String(a.risk_score ?? 0)).toFixed(0)}
                                </div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}