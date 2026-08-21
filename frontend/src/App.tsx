import { useEffect, useState } from "react";
import axios from "axios";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import "./App.css";
import Login from "./pages/Login";
import { api, getAuthToken } from "./services/api";

const PROJECT_ID = "db15c78c-5ab8-454a-bcb6-b96fb44087c2";

type Summary = {
  total_events: number;
  open_alerts: number;
  critical_alerts: number;
  high_alerts: number;
};

type Alert = {
  id: string;
  title: string;
  description: string | null;
  severity: string;
  status: string;
  source_ip: string | null;
  destination_ip: string | null;
  first_seen_at: string;
  last_seen_at: string;
  occurrence_count: number;
};

type TimelineItem = {
  timestamp: string;
  count: number;
};

type SourceItem = {
  source_ip: string;
  count: number;
};

function App() {
  const [authenticated, setAuthenticated] = useState(
    Boolean(getAuthToken()),
  );

  const [summary, setSummary] = useState<Summary>({
    total_events: 0,
    open_alerts: 0,
    critical_alerts: 0,
    high_alerts: 0,
  });

  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [timeline, setTimeline] = useState<TimelineItem[]>([]);
  const [sources, setSources] = useState<SourceItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authenticated) {
      setLoading(false);
      return;
    }

    const loadDashboard = async () => {
      try {
        setLoading(true);
        setError(null);

        const [
          summaryResponse,
          alertsResponse,
          timelineResponse,
          sourcesResponse,
        ] = await Promise.all([
          api.get<Summary>(
            `/api/v1/dashboard/projects/${PROJECT_ID}/summary`,
          ),
          api.get<Alert[]>(
            `/api/v1/dashboard/projects/${PROJECT_ID}/recent-alerts`,
          ),
          api.get<TimelineItem[]>(
            `/api/v1/dashboard/projects/${PROJECT_ID}/event-timeline`,
          ),
          api.get<SourceItem[]>(
            `/api/v1/dashboard/projects/${PROJECT_ID}/top-sources`,
          ),
        ]);

        setSummary(summaryResponse.data);
        setAlerts(alertsResponse.data);
        setTimeline([...timelineResponse.data].reverse());
        setSources(sourcesResponse.data);
      } catch (err) {
        if (axios.isAxiosError(err)) {
          if (err.response?.status === 401) {
            localStorage.removeItem("access_token");
            setAuthenticated(false);
            setError("Session expired. Please sign in again.");
            return;
          }

          setError(
            err.response?.data?.detail ??
              `API error: ${err.response?.status ?? "unknown"}`,
          );
        } else {
          setError("Gagal mengambil data dashboard.");
        }
      } finally {
        setLoading(false);
      }
    };

    loadDashboard();
  }, [authenticated]);

  if (!authenticated) {
    return (
      <Login
        onLogin={() => {
          setAuthenticated(true);
        }}
      />
    );
  }

  const formatTime = (value: string) => {
    return new Date(value).toLocaleTimeString("id-ID", {
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const severityClass = (severity: string) => {
    return `severity severity-${severity.toLowerCase()}`;
  };

  return (
    <div className="dashboard">
      <header className="topbar">
        <div>
          <p className="eyebrow">SECURITY OPERATIONS CENTER</p>
          <h1>CyberSentinel</h1>
        </div>

        <div className="system-status">
          <span className="status-dot" />
          <span>System Online</span>
        </div>
      </header>

      <main className="content">
        {error && <div className="error-banner">{error}</div>}

        <section className="stats-grid">
          <div className="stat-card">
            <span>Total Events</span>
            <strong>{summary.total_events}</strong>
            <small>Security events ingested</small>
          </div>

          <div className="stat-card">
            <span>Open Alerts</span>
            <strong>{summary.open_alerts}</strong>
            <small>Require investigation</small>
          </div>

          <div className="stat-card critical">
            <span>Critical Alerts</span>
            <strong>{summary.critical_alerts}</strong>
            <small>Immediate attention</small>
          </div>

          <div className="stat-card high">
            <span>High Alerts</span>
            <strong>{summary.high_alerts}</strong>
            <small>High-priority incidents</small>
          </div>
        </section>

        <section className="charts-grid">
          <div className="panel">
            <div className="panel-header">
              <div>
                <p className="panel-label">EVENT ACTIVITY</p>
                <h2>Event Timeline</h2>
              </div>
            </div>

            <div className="chart-container">
              {timeline.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={timeline}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={formatTime}
                    />
                    <YAxis />
                    <Tooltip
                      labelFormatter={(value) =>
                        new Date(String(value)).toLocaleString("id-ID")
                      }
                    />
                    <Line
                      type="monotone"
                      dataKey="count"
                      strokeWidth={3}
                      dot={{ r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="empty-state">
                  No event timeline data.
                </div>
              )}
            </div>
          </div>

          <div className="panel">
            <div className="panel-header">
              <div>
                <p className="panel-label">THREAT SOURCES</p>
                <h2>Top Source IPs</h2>
              </div>
            </div>

            <div className="chart-container">
              {sources.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={sources}
                    layout="vertical"
                    margin={{
                      left: 20,
                      right: 20,
                      top: 10,
                      bottom: 10,
                    }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis
                      type="category"
                      dataKey="source_ip"
                      width={100}
                    />
                    <Tooltip />
                    <Bar
                      dataKey="count"
                      radius={[0, 6, 6, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="empty-state">
                  No source data.
                </div>
              )}
            </div>
          </div>
        </section>

        <section className="panel alerts-panel">
          <div className="panel-header">
            <div>
              <p className="panel-label">INCIDENT RESPONSE</p>
              <h2>Recent Security Alerts</h2>
            </div>

            <span className="alert-count">
              {alerts.length} incidents
            </span>
          </div>

          {loading ? (
            <div className="empty-state">
              Loading dashboard...
            </div>
          ) : alerts.length === 0 ? (
            <div className="empty-state">
              No alerts found.
            </div>
          ) : (
            <div className="alerts-table-wrapper">
              <table className="alerts-table">
                <thead>
                  <tr>
                    <th>Detection</th>
                    <th>Severity</th>
                    <th>Status</th>
                    <th>Source IP</th>
                    <th>Occurrences</th>
                    <th>Last Seen</th>
                  </tr>
                </thead>

                <tbody>
                  {alerts.map((alert) => (
                    <tr key={alert.id}>
                      <td>
                        <div className="alert-title">
                          {alert.title}
                        </div>

                        <div className="alert-description">
                          {alert.description}
                        </div>
                      </td>

                      <td>
                        <span
                          className={severityClass(alert.severity)}
                        >
                          {alert.severity}
                        </span>
                      </td>

                      <td>
                        <span
                          className={`status status-${alert.status.toLowerCase()}`}
                        >
                          {alert.status}
                        </span>
                      </td>

                      <td className="mono">
                        {alert.source_ip ?? "-"}
                      </td>

                      <td>{alert.occurrence_count}</td>

                      <td className="mono">
                        {new Date(
                          alert.last_seen_at,
                        ).toLocaleString("id-ID")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;