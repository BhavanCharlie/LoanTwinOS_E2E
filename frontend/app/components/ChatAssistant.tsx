'use client';
import { useState, useEffect, useRef } from "react";
import { usePathname, useSearchParams } from "next/navigation";
import { getCopilotSuggestions, enhancedCopilotQuery, checkFeatureFlag } from "../../lib/api";

export default function ChatAssistant() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const loanId = Number(searchParams.get('loanId') || 1);
  
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: 'ai', text: 'Hello! I am your Deal Assistant. How can I help you analyze this deal set today?' }
  ]);
  const [input, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<Array<{question: string, action: any}>>([]);
  const [enabled, setEnabled] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  
  // Determine context from pathname
  const getContext = () => {
    if (pathname?.includes('/dlr')) return 'dlr';
    if (pathname?.includes('/clauses')) return 'clauses';
    if (pathname?.includes('/obligations')) return 'obligations';
    if (pathname?.includes('/trade-pack')) return 'trade';
    return 'general';
  };
  
  useEffect(() => {
    if (isOpen && enabled) {
      loadSuggestions();
    }
  }, [isOpen, loanId, enabled]);
  
  useEffect(() => {
    checkFeatureFlag("copilot_upgrades", loanId).then(setEnabled);
  }, [loanId]);
  
  const loadSuggestions = async () => {
    try {
      const context = getContext();
      const data = await getCopilotSuggestions(loanId, context);
      setSuggestions(data.suggestions || []);
    } catch (e) {
      console.error("Failed to load suggestions:", e);
    }
  };

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg = { role: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    const queryText = input;
    setQuery("");

    try {
      const context = getContext();
      const response = await enhancedCopilotQuery(loanId, queryText, context);
      
      setMessages(prev => [...prev, { 
        role: 'ai', 
        text: response.answer,
        actions: response.actions || []
      }]);
      
      // Reload suggestions after query
      loadSuggestions();
    } catch (e: any) {
      // Fallback to simple response
      let response = "I've analyzed the Deal Set. Could you be more specific? I can answer questions about covenants, cure periods, or assignments.";
      if (queryText.toLowerCase().includes('leverage')) response = "The Net Leverage covenant is defined in Section 7.02. The current limit is 4.0x, with a step-down to 3.5x after Year 2.";
      if (queryText.toLowerCase().includes('cure')) response = "According to Section 8.01, there is a 5-business day cure period for payment defaults and a 30-day period for other covenant breaches.";
      
      setMessages(prev => [...prev, { role: 'ai', text: response }]);
    }
  };
  
  const handleSuggestionClick = (suggestion: {question: string, action: any}) => {
    setQuery(suggestion.question);
    // Auto-send if enabled
    setTimeout(() => {
      handleSend();
    }, 100);
  };

  return (
    <div style={{ position: 'fixed', bottom: 30, right: 30, zIndex: 1000 }}>
      {isOpen ? (
        <div className="card" style={{ width: 350, height: 500, display: 'flex', flexDirection: 'column', padding: 0, boxShadow: '0 10px 40px rgba(0,0,0,0.4)', border: '1px solid var(--accent-primary)' }}>
          <div className="flex justify-between items-center" style={{ padding: '12px 16px', background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-subtle)' }}>
            <span style={{ fontWeight: 600 }}>💬 Deal Assistant</span>
            <button className="btn-icon btn" onClick={() => setIsOpen(false)}>×</button>
          </div>
          
          <div ref={scrollRef} style={{ flex: 1, overflowY: 'auto', padding: 16, display: 'flex', flexDirection: 'column', gap: 12 }}>
            {/* Suggested Questions (Step 5) */}
            {enabled && suggestions.length > 0 && (
              <div style={{ marginBottom: 8 }}>
                <div className="small" style={{ opacity: 0.7, marginBottom: 8 }}>Suggested questions:</div>
                <div className="flex flex-wrap gap-sm">
                  {suggestions.slice(0, 3).map((s, i) => (
                    <button
                      key={i}
                      className="btn"
                      style={{ padding: '4px 8px', fontSize: 11, whiteSpace: 'nowrap' }}
                      onClick={() => handleSuggestionClick(s)}
                    >
                      {s.question.length > 30 ? s.question.substring(0, 30) + '...' : s.question}
                    </button>
                  ))}
                </div>
              </div>
            )}
            
            {messages.map((m: any, i) => (
              <div key={i} style={{ alignSelf: m.role === 'ai' ? 'flex-start' : 'flex-end', maxWidth: '85%' }}>
                <div className={`small ${m.role === 'ai' ? 'card-inner' : 'pill active'}`} style={{ padding: '8px 12px', borderRadius: 12, background: m.role === 'ai' ? 'var(--bg-elevated)' : 'var(--accent-primary)', color: m.role === 'ai' ? 'var(--text-primary)' : 'white' }}>
                  {m.text}
                  {m.actions && m.actions.length > 0 && (
                    <div className="flex gap-sm mt-sm" style={{ marginTop: 8 }}>
                      {m.actions.map((action: any, ai: number) => (
                        <button
                          key={ai}
                          className="btn success"
                          style={{ padding: '2px 6px', fontSize: 10 }}
                          onClick={() => {
                            if (action.type === 'jump_to_obligations') {
                              window.location.href = `/obligations?loanId=${loanId}`;
                            } else if (action.type === 'jump_to_dlr') {
                              window.location.href = `/dlr?loanId=${loanId}`;
                            }
                          }}
                        >
                          {action.type === 'jump_to_obligations' ? 'View Obligations' : 
                           action.type === 'jump_to_dlr' ? 'View DLR' : 'View'}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
          
          <div className="flex gap-sm" style={{ padding: 12, borderTop: '1px solid var(--border-subtle)' }}>
            <input className="input" style={{ padding: '8px 12px', fontSize: 13 }} placeholder="Ask about this deal..." value={input} onChange={e => setQuery(e.target.value)} onKeyPress={e => e.key === 'Enter' && handleSend()} />
            <button className="btn primary" style={{ padding: '8px 12px' }} onClick={handleSend}>Send</button>
          </div>
        </div>
      ) : (
        <button className="btn primary" style={{ borderRadius: '50%', width: 60, height: 60, fontSize: 24, boxShadow: '0 8px 24px rgba(59, 130, 246, 0.4)' }} onClick={() => setIsOpen(true)}>
          💬
        </button>
      )}
    </div>
  );
}


