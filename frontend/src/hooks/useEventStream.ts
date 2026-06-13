import { useEffect, useRef, useState, useCallback } from 'react';

export interface LiveEvent {
    event_id: string;
    event_type: string;
    severity: string;
    source_ip: string;
    timestamp: string;
}

export function useEventStream() {
    const [events, setEvents] = useState<LiveEvent[]>([]);
    const [connected, setConnected] = useState(false);

    const wsRef = useRef<WebSocket | null>(null);

    const connect = useCallback(() => {
        const ws = new WebSocket('ws://localhost:8000/ws/events');

        wsRef.current = ws;

        ws.onopen = () => {
            console.log('Events WebSocket connected');
            setConnected(true);
        };

        ws.onclose = () => {
            console.log('Events WebSocket disconnected');
            setConnected(false);

            // Reconnect after 3 seconds
            setTimeout(connect, 3000);
        };

        ws.onerror = (error) => {
            console.error('Events WebSocket error:', error);
        };

        ws.onmessage = (e) => {
            console.log('EVENT RECEIVED:', e.data);

            try {
                const data: LiveEvent = JSON.parse(e.data);

                setEvents((prev) =>
                    [data, ...prev].slice(0, 200)
                );
            } catch (err) {
                console.error('Failed to parse event:', err);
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
        events,
        connected,
    };
}