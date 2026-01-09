export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8005";

async function handle(res: Response) {
  if (!res.ok) {
    const t = await res.text();
    throw new Error(t || res.statusText);
  }
  return res.json();
}

export async function createLoan(name: string) {
  return handle(await fetch(`${API_BASE}/api/loans`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({name})
  }));
}

export async function createSampleLoan() {
  return handle(await fetch(`${API_BASE}/api/loans/sample`, { method: "POST" }));
}

export async function socialLogin(full_name: string, email: string, social_provider: string) {
  return handle(await fetch(`${API_BASE}/api/auth/social-login`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ full_name, email, social_provider })
  }));
}

export async function login(email: string, password: string) {
  return handle(await fetch(`${API_BASE}/api/auth/login`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ email, password })
  }));
}

export async function register(full_name: string, email: string, password: string) {
  return handle(await fetch(`${API_BASE}/api/auth/register`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ full_name, email, password })
  }));
}

export async function uploadDoc(loanId: number, file: File) {
  const fd = new FormData();
  fd.append("file", file);
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/documents`, { method: "POST", body: fd }));
}

export async function getLoanDocuments(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/documents`));
}

export async function processDoc(loanId: number, documentId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/process-document/${documentId}`, { method: "POST" }));
}

export async function getDLR(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/dlr`));
}

export async function getClauses(loanId: number, query?: string) {
  const q = query ? `?query=${encodeURIComponent(query)}` : "";
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/clauses${q}`));
}

export async function getObligations(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/obligations`));
}

export async function getTradePack(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/trade-pack`));
}

export function getDocumentUrl(documentId: number) {
  return `${API_BASE}/api/documents/${documentId}/file`;
}

export async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    return res.ok;
  } catch (e) {
    return false;
  }
}

// Decision Objects (Step 2)
export interface DecisionObject {
  id: number;
  loan_id: number;
  decision_type: string;
  risk_level: string;
  trade_ready_score?: number;
  blocking_issues: string[];
  recommended_actions: string[];
  evidence: Array<{
    term: string;
    quote: string;
    page: number;
    document_id?: number;
    citation_id?: number;
    confidence: number;
  }>;
  reviewer_state: string;
  reviewer_user_id?: number;
  reviewer_name?: string;
  reviewed_at?: string;
  ai_confidence: number;
  created_at: string;
  updated_at: string;
}

export async function generateDecisions(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/decisions/generate`, { method: "POST" }));
}

export async function getDecisions(loanId: number): Promise<DecisionObject[]> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/decisions`));
}

export async function getDecision(loanId: number, decisionId: number): Promise<DecisionObject> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/decisions/${decisionId}`));
}

export async function updateDecisionReview(
  loanId: number,
  decisionId: number,
  reviewerState: string,
  reviewerUserId: number,
  reviewerName: string,
  reviewComment?: string
) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/decisions/${decisionId}/review`, {
    method: "PUT",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      reviewer_state: reviewerState,
      reviewer_user_id: reviewerUserId,
      reviewer_name: reviewerName,
      review_comment: reviewComment
    })
  }));
}

// Re-export checkFeatureFlag from featureFlags
export { checkFeatureFlag } from "./featureFlags";

// Verification (Step 3)
export interface VerificationReview {
  id: number;
  loan_id: number;
  entity_type: string;
  entity_id: number;
  reviewer_user_id: number;
  review_status: string;
  review_comment?: string;
  confidence_score?: number;
  reviewed_at: string;
}

export interface ConfidenceHeatmapItem {
  entity_type: string;
  entity_id: number;
  entity_name: string;
  confidence: number;
  needs_review: boolean;
  page_number?: number;
}

export async function getVerificationStatus(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/verification/status`));
}

export async function getConfidenceHeatmap(loanId: number): Promise<ConfidenceHeatmapItem[]> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/verification/heatmap`));
}

export async function submitVerificationReview(
  loanId: number,
  entityType: string,
  entityId: number,
  reviewerUserId: number,
  reviewStatus: string,
  reviewComment?: string
): Promise<VerificationReview> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/verification/review`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      entity_type: entityType,
      entity_id: entityId,
      reviewer_user_id: reviewerUserId,
      review_status: reviewStatus,
      review_comment: reviewComment
    })
  }));
}

export async function getVerificationReviews(loanId: number, entityType?: string): Promise<VerificationReview[]> {
  const params = entityType ? `?entity_type=${entityType}` : "";
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/verification/reviews${params}`));
}

// Timeline (Step 4)
export interface TimelineEvent {
  id: number;
  loan_id: number;
  event_type: string;
  event_date: string;
  title: string;
  description: string;
  related_entities: Record<string, number>;
  severity: string;
  created_at: string;
}

export async function getTimeline(loanId: number, autoGenerate: boolean = true): Promise<TimelineEvent[]> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/timeline?auto_generate=${autoGenerate}`));
}

export async function createTimelineEvent(
  loanId: number,
  eventType: string,
  eventDate: string,
  title: string,
  description: string,
  relatedEntities?: Record<string, number>,
  severity: string = "INFO"
): Promise<TimelineEvent> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/timeline`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      event_type: eventType,
      event_date: eventDate,
      title,
      description,
      related_entities: relatedEntities || {},
      severity
    })
  }));
}

export async function exportTimeline(loanId: number) {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/timeline/export`));
}

// Copilot (Step 5)
export interface CopilotSuggestion {
  question: string;
  action: any;
}

export interface CopilotResponse {
  answer: string;
  actions: Array<any>;
  confidence: number;
}

export async function getCopilotSuggestions(loanId: number, context: string = "general"): Promise<{suggestions: CopilotSuggestion[], workflow_insights: any}> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/copilot/suggestions?context=${context}`));
}

export async function enhancedCopilotQuery(loanId: number, query: string, context: string = "general"): Promise<CopilotResponse> {
  return handle(await fetch(`${API_BASE}/api/loans/${loanId}/copilot/query`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ query, context })
  }));
}

// Memos (Step 6)
export function getTransferMemoUrl(loanId: number) {
  return `${API_BASE}/api/loans/${loanId}/memos/transfer`;
}

export function getComplianceSnapshotUrl(loanId: number) {
  return `${API_BASE}/api/loans/${loanId}/memos/compliance`;
}
