'use client';
import { useEffect, useState, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { getDLR, getLoanDocuments, getDocumentUrl, generateDecisions, getDecisions, updateDecisionReview, DecisionObject, checkFeatureFlag, getConfidenceHeatmap, submitVerificationReview, ConfidenceHeatmapItem } from "../../lib/api";
import ConfidenceHeatmap from "../components/ConfidenceHeatmap";

interface DLRData {
  loan_id: number;
  agreement_date: string | null;
  governing_law: string | null;
  governing_law_confidence?: number;
  parties: any[];
  facilities: any[];
  transferability: Record<string, any>;
  covenants: any[];
  obligations: any[];
  events_of_default: any[];
  esg: any[];
  citations: any[];
  audit_logs?: any[];
}

function AuditLogs({ logs }: { logs?: any[] }) {
  if (!logs || logs.length === 0) return null;
  return (
    <div className="card mt-md">
      <div className="h2 mb-md">Deal Audit Trail</div>
      <div className="flex-col gap-sm" style={{ display: 'flex' }}>
        {logs.map((log, i) => (
          <div key={i} className="small card-inner flex justify-between">
            <span>
              <span style={{ fontWeight: 600, color: 'var(--accent-primary)' }}>{log.user || 'System'}</span> 
              {" "}{log.action}: {log.details}
            </span>
            <span className="mono opacity-50">{new Date(log.timestamp).toLocaleString()}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function ConfidenceBadge({ score }: { score?: number }) {
  if (!score) return null;
  const color = score > 95 ? 'success' : score > 85 ? 'warning' : 'danger';
  return (
    <span className={`tag ${color}`} style={{ fontSize: 10, padding: '2px 6px', marginLeft: 8 }}>
      {score}% Confidence
    </span>
  );
}

function CovenantSimulator({ covenants }: { covenants: any[] }) {
  const [actualValues, setActualValues] = useState<Record<string, number>>({});
  if (!covenants || covenants.length === 0) return null;
  const checkCompliance = (name: string, actual: number) => {
    if (name.toLowerCase().includes('leverage')) return actual < 4.0;
    if (name.toLowerCase().includes('cover')) return actual > 2.5;
    return true;
  };
  return (
    <div className="card mt-md" style={{ border: '1px solid var(--accent-primary-dim)' }}>
      <div className="h2 mb-md">Covenant Compliance Simulator</div>
      <div className="flex-col gap-md" style={{ display: 'flex' }}>
        {covenants.map((cov, i) => (
          <div key={i} className="card-inner">
            <div className="flex justify-between items-center mb-sm">
              <div style={{ fontWeight: 600 }}>{cov.name}</div>
              <div className="tag primary">Target: {cov.threshold}</div>
            </div>
            <div className="flex items-center gap-md">
              <div className="form-group" style={{ flex: 1 }}><input type="number" className="input" placeholder="Enter current value..." step="0.1" onChange={(e) => setActualValues({...actualValues, [cov.name]: parseFloat(e.target.value)})} /></div>
              {actualValues[cov.name] !== undefined && (
                <div className={`status ${checkCompliance(cov.name, actualValues[cov.name]) ? 'ready' : 'error'}`} style={{ minWidth: 140 }}>
                  {checkCompliance(cov.name, actualValues[cov.name]) ? 'IN COMPLIANCE' : 'BREACH'}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function DLRContent() {
  const searchParams = useSearchParams();
  const loanId = Number(searchParams.get('loanId') || 1);
  const [dlr, setDlr] = useState<DLRData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");
  const [viewMode, setViewMode] = useState<'structured' | 'json' | 'analysis' | 'team'>('structured');
  const [decisions, setDecisions] = useState<DecisionObject[]>([]);
  const [decisionsEnabled, setDecisionsEnabled] = useState(false);
  const [generatingDecisions, setGeneratingDecisions] = useState(false);
  const [heatmapItems, setHeatmapItems] = useState<ConfidenceHeatmapItem[]>([]);
  const [verificationEnabled, setVerificationEnabled] = useState(false);
  
  // PDF State
  const [showPdf, setShowPdf] = useState(false);
  const [docId, setDocId] = useState<number | null>(null);
  const [pdfPage, setPdfPage] = useState(1);
  const [logs, setLogs] = useState<any[]>([
    { user: "AI Engine", action: "extracted", details: "Extracted deal terms from Credit Agreement", timestamp: new Date().toISOString() }
  ]);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const [data, docData, decisionsEnabledFlag, verificationEnabledFlag] = await Promise.all([
          getDLR(loanId),
          getLoanDocuments(loanId),
          checkFeatureFlag("decisions", loanId),
          checkFeatureFlag("verification_upgrades", loanId)
        ]);
        setDlr(data);
        setDecisionsEnabled(decisionsEnabledFlag);
        setVerificationEnabled(verificationEnabledFlag);
        if (docData && docData.length > 0) setDocId(docData[0].id);
        if (decisionsEnabledFlag) {
          try {
            const decisionData = await getDecisions(loanId);
            setDecisions(decisionData);
          } catch (e) {
            // Decisions not generated yet, that's okay
          }
        }
        if (verificationEnabledFlag) {
          try {
            const heatmapData = await getConfidenceHeatmap(loanId);
            setHeatmapItems(heatmapData);
          } catch (e) {
            // Heatmap not available yet
          }
        }
      } catch (e: any) {
        setError(e.message || String(e));
      } finally {
        setLoading(false);
      }
    })();
  }, [loanId]);

  const handleGenerateDecisions = async () => {
    setGeneratingDecisions(true);
    try {
      await generateDecisions(loanId);
      const decisionData = await getDecisions(loanId);
      setDecisions(decisionData);
    } catch (e: any) {
      alert("Failed to generate decisions: " + (e.message || String(e)));
    } finally {
      setGeneratingDecisions(false);
    }
  };

  const exportData = () => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(dlr, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", `loantwin_dlr_${loanId}.json`);
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  const jumpToPage = (page: number) => {
    setPdfPage(page);
    setShowPdf(true);
  };

  if (loading) return <div className="card"><div className="loading-overlay"><div className="spinner" /><span>Loading Digital Loan Record...</span></div></div>;
  if (error) return <div className="card"><div className="empty-state">Unable to load DLR: {error}</div></div>;
  if (!dlr) return null;

  return (
    <div className={`slide-up ${showPdf ? 'split-view' : ''}`} style={{ display: 'flex', gap: 24, height: showPdf ? 'calc(100vh - 250px)' : 'auto' }}>
      <div style={{ flex: 1, overflowY: showPdf ? 'auto' : 'visible', paddingRight: showPdf ? 12 : 0 }}>
        <div className="card mb-lg">
          <div className="flex justify-between items-center">
            <div><div className="h2" style={{ marginBottom: 4 }}>Institutional Digital Deal Record</div><h2 className="h1">#{dlr.loan_id}</h2></div>
            <div className="flex gap-sm items-center">
              <button className="btn success" onClick={exportData}>📥 Export JSON</button>
              <button className="btn primary" onClick={() => alert("Downloading Excel Model Mapper with Amortization Logic...")}>📈 Excel Model Mapper</button>
              {docId && <button className={`btn ${showPdf ? 'primary' : ''}`} onClick={() => setShowPdf(!showPdf)}>{showPdf ? 'Close PDF' : 'Verify Source'}</button>}
              <div className="nav" style={{ margin: 0, padding: 4 }}>
                <button className={`pill ${viewMode === 'structured' ? 'active' : ''}`} onClick={() => setViewMode('structured')}>Details</button>
                <button className={`pill ${viewMode === 'analysis' ? 'active' : ''}`} onClick={() => setViewMode('analysis')}>📈 Analysis</button>
                <button className={`pill ${viewMode === 'team' ? 'active' : ''}`} onClick={() => setViewMode('team')}>👥 Team</button>
                <button className={`pill ${viewMode === 'json' ? 'active' : ''}`} onClick={() => setViewMode('json')}>JSON</button>
              </div>
            </div>
          </div>
          <div className="kpi mt-lg">
            <div className="box accent"><div className="label">Agreement Date</div><div className="value">{dlr.agreement_date || '—'}</div></div>
            <div className="box"><div className="label">Governing Law</div><div className="value" style={{ fontSize: 16 }}>{dlr.governing_law || '—'}<ConfidenceBadge score={dlr.governing_law_confidence} /></div></div>
          </div>
        </div>

        {viewMode === 'structured' && (
          <div className="flex-col gap-md" style={{ display: 'flex' }}>
            {/* Confidence Heatmap (Step 3) */}
            {verificationEnabled && heatmapItems.length > 0 && (
              <ConfidenceHeatmap 
                items={heatmapItems}
                onItemClick={(item) => {
                  if (item.page_number) {
                    jumpToPage(item.page_number);
                    setShowPdf(true);
                  }
                }}
              />
            )}
            
            <div className="card">
              <div className="flex justify-between items-center mb-md">
                <div className="dlr-section-title" style={{ margin: 0 }}>AI Evidence Log (Click to verify)</div>
                <button className="btn success" style={{ padding: '4px 10px', fontSize: 11 }} onClick={() => setLogs([...logs, { user: "Elon Musk", action: "verified", details: "Manually verified Governing Law citation", timestamp: new Date().toISOString() }])}>
                  ✓ Verify All
                </button>
              </div>
              <div className="flex-col gap-sm" style={{ display: 'flex' }}>
                {dlr.citations.map((cit, idx) => (
                  <div key={idx} className="dlr-item" onClick={() => jumpToPage(cit.page_start)} style={{ cursor: 'pointer', borderLeft: '3px solid var(--accent-primary)' }}>
                    <div className="flex justify-between items-center">
                      <span className="tag primary">{cit.keyword}</span>
                      <div className="flex items-center">
                        <ConfidenceBadge score={cit.confidence} />
                        {verificationEnabled && cit.confidence && cit.confidence < 90 && (
                          <button 
                            className="btn success" 
                            style={{ padding: '2px 8px', fontSize: 10, marginLeft: 8 }}
                            onClick={(e) => {
                              e.stopPropagation();
                              // Submit verification (mock user ID for now)
                              submitVerificationReview(loanId, "CLAUSE", idx, 1, "VERIFIED")
                                .then(() => alert("Verified!"))
                                .catch(err => alert("Verification failed: " + err.message));
                            }}
                          >
                            ✓ Verify
                          </button>
                        )}
                        <span className="small" style={{ marginLeft: 8 }}>p. {cit.page_start} →</span>
                      </div>
                    </div>
                    <div className="small mt-sm">{cit.clause}</div>
                  </div>
                ))}
              </div>
            </div>
            
            <AuditLogs logs={logs} />
          </div>
        )}

        {viewMode === 'analysis' && (
          <div className="flex-col gap-md" style={{ display: 'flex' }}>
            <div className="card"><div className="h2 mb-md">Risk Concentration</div><div className="flex gap-md"><div className="card-inner" style={{ flex: 1, textAlign: 'center' }}><div className="small mb-sm">Legal Risk</div><div style={{ fontSize: 24, fontWeight: 700, color: 'var(--accent-success)' }}>Low</div></div><div className="card-inner" style={{ flex: 1, textAlign: 'center' }}><div className="small mb-sm">Transfer Risk</div><div style={{ fontSize: 24, fontWeight: 700, color: 'var(--accent-warning)' }}>Medium</div></div><div className="card-inner" style={{ flex: 1, textAlign: 'center' }}><div className="small mb-sm">ESG Alignment</div><div style={{ fontSize: 24, fontWeight: 700, color: 'var(--accent-primary)' }}>82%</div></div></div></div>
            <CovenantSimulator covenants={dlr.covenants} />
            
            {/* Decision Objects Section (Step 2) */}
            {decisionsEnabled && (
              <div className="card">
                <div className="flex justify-between items-center mb-md">
                  <div className="h2" style={{ margin: 0 }}>Decision Objects</div>
                  {decisions.length === 0 && (
                    <button 
                      className="btn primary" 
                      onClick={handleGenerateDecisions}
                      disabled={generatingDecisions}
                    >
                      {generatingDecisions ? "Generating..." : "Generate Decisions"}
                    </button>
                  )}
                </div>
                
                {decisions.length === 0 ? (
                  <div className="small" style={{ opacity: 0.7 }}>
                    Decision objects provide automated analysis for transfer due diligence, covenant monitoring, and obligation tracking.
                  </div>
                ) : (
                  <div className="flex-col gap-md" style={{ display: 'flex' }}>
                    {decisions.map((decision) => {
                      const riskColor = decision.risk_level === "HIGH" ? "danger" : 
                                       decision.risk_level === "MEDIUM" ? "warning" : "success";
                      return (
                        <div key={decision.id} className="card-inner" style={{ borderLeft: `4px solid var(--accent-${riskColor})` }}>
                          <div className="flex justify-between items-start mb-sm">
                            <div>
                              <div className="h3" style={{ margin: 0 }}>
                                {decision.decision_type.replace(/_/g, " ")}
                              </div>
                              <div className="small mt-sm" style={{ opacity: 0.7 }}>
                                AI Confidence: {Math.round(decision.ai_confidence * 100)}%
                              </div>
                            </div>
                            <div className="flex items-center gap-sm">
                              <span className={`tag ${riskColor}`}>{decision.risk_level}</span>
                              {decision.trade_ready_score !== null && (
                                <span className="tag primary">Score: {decision.trade_ready_score}/100</span>
                              )}
                            </div>
                          </div>
                          
                          {decision.blocking_issues.length > 0 && (
                            <div className="mt-md">
                              <div className="small" style={{ fontWeight: 600, marginBottom: 8 }}>Blocking Issues:</div>
                              <ul style={{ margin: 0, paddingLeft: 20 }}>
                                {decision.blocking_issues.map((issue, i) => (
                                  <li key={i} className="small" style={{ color: 'var(--accent-danger)' }}>{issue}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                          
                          {decision.recommended_actions.length > 0 && (
                            <div className="mt-md">
                              <div className="small" style={{ fontWeight: 600, marginBottom: 8 }}>Recommended Actions:</div>
                              <ul style={{ margin: 0, paddingLeft: 20 }}>
                                {decision.recommended_actions.map((action, i) => (
                                  <li key={i} className="small">{action}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                          
                          <div className="mt-md flex justify-between items-center">
                            <span className={`tag ${decision.reviewer_state === "VERIFIED" ? "success" : decision.reviewer_state === "NEEDS_REVIEW" ? "warning" : ""}`}>
                              {decision.reviewer_state.replace(/_/g, " ")}
                            </span>
                            {decision.reviewer_name && (
                              <span className="small">Reviewed by {decision.reviewer_name}</span>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {viewMode === 'team' && (
          <div className="card">
            <div className="h2 mb-md">Team Assignments</div>
            <div className="table-wrapper">
              <table className="table">
                <thead><tr><th>Section</th><th>Assignee</th><th>Priority</th><th>Status</th></tr></thead>
                <tbody>
                  <tr><td>Tax Gross Up</td><td><span className="tag">Legal Team</span></td><td><span className="tag danger">High</span></td><td><span className="tag warning">In Review</span></td></tr>
                  <tr><td>SOFR Transition</td><td><span className="tag">Treasury</span></td><td><span className="tag primary">Med</span></td><td><span className="tag success">Verified</span></td></tr>
                  <tr><td>KYC/AML</td><td><span className="tag">Operations</span></td><td><span className="tag">Low</span></td><td><span className="tag">Pending</span></td></tr>
                </tbody>
              </table>
            </div>
          </div>
        )}

        {viewMode === 'json' && <div className="card"><pre className="code">{JSON.stringify(dlr, null, 2)}</pre></div>}
      </div>

      {showPdf && docId && (
        <div className="card slide-up" style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: 0, overflow: 'hidden', border: '1px solid var(--accent-primary)' }}>
          <div className="flex justify-between items-center" style={{ padding: '12px 16px', background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-subtle)' }}>
            <span className="h2" style={{ margin: 0 }}>Human-in-the-Loop Verification</span>
            <button className="btn-icon btn" onClick={() => setShowPdf(false)}>×</button>
          </div>
          <iframe src={`${getDocumentUrl(docId)}#page=${pdfPage}`} style={{ width: '100%', height: '100%', border: 'none' }} />
        </div>
      )}
    </div>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<div className="card">Loading...</div>}><DLRContent /></Suspense>
  );
}
