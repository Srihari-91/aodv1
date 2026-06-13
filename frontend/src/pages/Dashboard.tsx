import { useMemo } from 'react';
import { useEventStream } from '../hooks/useEventStream';
import { useAlertStream } from '../hooks/useAlertStream';

import SOCHeader from '../components/soc/SOCHeader';
import KPICards from '../components/soc/KPICards';
import PacketFlowViz from '../components/soc/PacketFlowViz';
import MitreHeatmap from '../components/soc/MitreHeatmap';
import EventRateMonitor from '../components/soc/EventRateMonitor';
import SourceNodeMap from '../components/soc/SourceNodeMap';
import AlertCommandCenter from '../components/soc/AlertCommandCenter';
import EventDistribution from '../components/soc/EventDistribution';
import LiveEventStream from '../components/soc/LiveEventStream';

export default function Dashboard() {
  const { events, connected: eventsConnected } = useEventStream();
  const { alerts, connected: alertsConnected } = useAlertStream();

  // Derive KPI values
  const totalEvents = events.length;
  const totalAlerts = alerts.length;
  const criticalAlerts = useMemo(
    () => alerts.filter((a) => a.severity === 'critical' || a.severity === 'high').length,
    [alerts]
  );
  const activeSourceIPs = useMemo(() => {
    const ips = new Set<string>();
    events.forEach((e) => { if (e.source_ip) ips.add(e.source_ip); });
    return ips.size;
  }, [events]);

  const lastEventTimestamp = events.length > 0 ? events[0].timestamp : null;

  return (
    <div className="min-h-screen bg-soc-bg text-white">
      <SOCHeader eventsConnected={eventsConnected} alertsConnected={alertsConnected} />

      <main className="p-6 space-y-6 max-w-[1600px] mx-auto">
        {/* KPI Cards */}
        <KPICards
          totalEvents={totalEvents}
          totalAlerts={totalAlerts}
          criticalAlerts={criticalAlerts}
          activeSourceIPs={activeSourceIPs}
        />

        {/* Row: Packet Flow + MITRE Heatmap */}
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-7">
            <PacketFlowViz lastEventTimestamp={lastEventTimestamp} eventCount={totalEvents} />
          </div>
          <div className="xl:col-span-5">
            <MitreHeatmap alerts={alerts} />
          </div>
        </div>

        {/* Row: Event Rate + Source Node Map */}
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <div className="xl:col-span-7">
            <EventRateMonitor events={events} />
          </div>
          <div className="xl:col-span-5">
            <SourceNodeMap events={events} />
          </div>
        </div>

        {/* Alert Command Center — full width */}
        <AlertCommandCenter alerts={alerts} connected={alertsConnected} />

        {/* Event Distribution */}
        <EventDistribution events={events} />

        {/* Live Event Stream */}
        <LiveEventStream events={events} connected={eventsConnected} />
      </main>
    </div>
  );
}