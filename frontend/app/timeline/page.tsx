'use client';
import { useEffect, useState, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { getTimeline, exportTimeline, TimelineEvent, checkFeatureFlag } from "../../lib/api";

function TimelineContent() {
  const searchParams = useSearchParams();
  const loanId = Number(searchParams.get('loanId') || 1);
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [enabled, setEnabled] = useState(false);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const featureEnabled = await checkFeatureFlag("timeline", loanId);
        setEnabled(featureEnabled);
        
        if (featureEnabled) {
          const data = await getTimeline(loanId);
          setEvents(data);
        }
      } catch (e: any) {
        setError(e.message || String(e));
      } finally {
        setLoading(false);
      }
    })();
  }, [loanId]);

  const handleExport = async () => {
    try {
      const data = await exportTimeline(loanId);
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(data, null, 2));
      const downloadAnchorNode = document.createElement('a');
      downloadAnchorNode.setAttribute("href", dataStr);
      downloadAnchorNode.setAttribute("download", `timeline_loan_${loanId}.json`);
      document.body.appendChild(downloadAnchorNode);
      downloadAnchorNode.click();
      downloadAnchorNode.remove();
    } catch (e: any) {
      alert("Export failed: " + (e.message || String(e)));
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "CRITICAL": return "danger";
      case "WARN": return "warning";
      default: return "primary";
    }
  };

  const getEventIcon = (eventType: string) => {
    switch (eventType) {
      case "AGREEMENT_SIGNED": return "📝";
      case "AMENDMENT": return "📄";
      case "OBLIGATION_DUE": return "📅";
      case "COVENANT_TEST": return "📊";
      case "TRANSFER_ATTEMPT": return "🔄";
      case "BREACH": return "⚠️";
      case "CURE": return "✅";
      default: return "📌";
    }
  };

  if (loading) {
    return <div className="card"><div className="loading-overlay"><div className="spinner" /><span>Loading timeline...</span></div></div>;
  }

  if (error) {
    return (
      <div className="card">
        <div className="empty-state">
          <div style={{ fontSize: 40, marginBottom: 16 }}>📅</div>
          <div className="h2">Unable to Load Timeline</div>
          <p className="small">{error}</p>
        </div>
      </div>
    );
  }

  if (!enabled) {
    return (
      <div className="card">
        <div className="empty-state">
          <div className="h2">Timeline Feature Not Enabled</div>
          <p className="small">Enable the timeline feature flag to view loan events.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="slide-up">
      <div className="card mb-md">
        <div className="flex justify-between items-center">
          <div>
            <div className="h2">Loan Intelligence Timeline</div>
            <h2 className="h3 mt-sm">Chronological Event History</h2>
          </div>
          <button className="btn success" onClick={handleExport}>📥 Export JSON</button>
        </div>
      </div>

      <div className="card">
        {events.length === 0 ? (
          <div className="empty-state">No timeline events found. Timeline will auto-generate from loan data.</div>
        ) : (
          <div className="flex-col gap-lg" style={{ display: 'flex', paddingLeft: 20, borderLeft: '2px solid var(--border-subtle)' }}>
            {events.map((event, idx) => (
              <div key={event.id} className="slide-up" style={{ position: 'relative', animationDelay: `${idx * 50}ms` }}>
                {/* Timeline Dot */}
                <div style={{ 
                  position: 'absolute', left: -29, top: 0, width: 16, height: 16, 
                  borderRadius: '50%', background: `var(--accent-${getSeverityColor(event.severity)})`,
                  border: '4px solid var(--bg-card)', zIndex: 2
                }} />
                
                <div className="flex justify-between items-start">
                  <div style={{ flex: 1 }}>
                    <div className="flex items-center gap-sm mb-sm">
                      <span style={{ fontSize: 20 }}>{getEventIcon(event.event_type)}</span>
                      <span className="small mono" style={{ color: 'var(--accent-primary)', fontWeight: 600 }}>
                        {new Date(event.event_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                      </span>
                      <span className={`tag ${getSeverityColor(event.severity)}`} style={{ fontSize: 10 }}>
                        {event.severity}
                      </span>
                    </div>
                    <div style={{ fontWeight: 700, fontSize: 16, marginTop: 4 }}>{event.title}</div>
                    <div className="small mt-sm" style={{ maxWidth: 600, opacity: 0.8 }}>{event.description}</div>
                    {Object.keys(event.related_entities).length > 0 && (
                      <div className="small mt-sm" style={{ opacity: 0.6 }}>
                        Related: {Object.entries(event.related_entities).map(([k, v]) => `${k}: ${v}`).join(", ")}
                      </div>
                    )}
                  </div>
                </div>
                <div className="divider" style={{ margin: '20px 0 0 0' }} />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<div className="card">Loading...</div>}>
      <TimelineContent />
    </Suspense>
  );
}


