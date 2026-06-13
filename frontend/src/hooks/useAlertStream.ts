import { useEffect, useRef, useState, useCallback } from 'react';

export interface LiveAlert {
    alert_id?: string;
    alert_type?: string;

    id?: string;
    title?: string;

    severity: string;
    source_ip: string;
    timestamp: string;

    description?: string;

    kill_chain?: string;

    mitre_tactic?: string;
    mitre_technique?: string;

    risk_score?: number | string;

    event_type?: string;
}
export function useAlertStream() {
    const [alerts, setAlerts] = useState<LiveAlert[]>([]);
    const [connected, setConnected] = useState(false);

    const wsRef = useRef<WebSocket | null>(null);

    const connect = useCallback(() => {
        const ws = new WebSocket('ws://localhost:8000/ws/alerts');

        wsRef.current = ws;

        ws.onopen = () => {
            console.log('Alerts WebSocket connected');
            setConnected(true);
        };

        ws.onclose = () => {
            console.log('Alerts WebSocket disconnected');
            setConnected(false);

            setTimeout(connect, 3000);
        };

        ws.onerror = (err) => {
            console.error('Alerts WebSocket error:', err);
        };

        ws.onmessage = (e) => {
            console.log('ALERT RECEIVED:', e.data);

            try {
                const data: LiveAlert = JSON.parse(e.data);

                setAlerts((prev) =>
                    [data, ...prev].slice(0, 200)
                );
            } catch (err) {
                console.error(err);
            }
        };
    }, []);

    useEffect(() => {
        connect();

        return () => {
            wsRef.current?.close();
        };
    }, [connect]);

    return {
        alerts,
        connected,
    };
}