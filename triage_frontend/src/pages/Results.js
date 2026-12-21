import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { priorityOnTenPointScale } from '../score';
import {
  ArrowLeft,
  Target,
  Zap,
  BarChart2,
  Building2,
  GitBranch,
  Clock,
  MessageSquare,
  FileText,
  BookOpen,
  ChevronDown,
  ChevronUp,
  CheckCircle2,
  User,
  Mail,
  Phone,
  Globe,
  Hash,
} from 'lucide-react';

function UrgencyBadge({ urgency }) {
  const level = (urgency || '').toLowerCase();
  return (
    <span className={`urgency-badge ${level}`}>
      <Zap size={11} strokeWidth={2.5} />
      {urgency || 'Unknown'}
    </span>
  );
}

function ScoreBar({ value, max = 10, color }) {
  const pct = Math.min(100, (value / max) * 100);
  return (
    <div className="score-bar-track">
      <div
        className={`score-bar-fill ${color || ''}`}
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}

export default function Results() {
  const navigate  = useNavigate();
  const location  = useLocation();
  const result    = location.state?.result;

  const [jsonOpen, setJsonOpen] = useState(false);

  if (!result) {
    return (
      <div className="page-wrapper" style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ textAlign: 'center', padding: 40 }}>
          <p style={{ color: 'var(--text-muted)', marginBottom: 16 }}>No triage result found.</p>
          <button className="btn-primary" onClick={() => navigate('/')}>
            <ArrowLeft size={15} /> Back to Submit
          </button>
        </div>
      </div>
    );
  }

  const {
    ticket_text,
    language,
    intent,
    urgency,
    priority_score,
    department,
    sla,
    summary,
    retrieved_articles = [],
    suggested_reply,
    routing_reason,
    confidence,
    status,
    customer,
    mode,
  } = result;

  const priorityOutOfTen = priorityOnTenPointScale(priority_score);

  const customerName  = customer?.name  || result.name  || '—';
  const customerEmail = customer?.email || result.email || '—';
  const customerPhone = customer?.phone || result.phone || '—';

  const confidencePct = Math.min(100, (confidence || 0) * 100);

  const articles = Array.isArray(retrieved_articles)
    ? retrieved_articles
    : Object.values(retrieved_articles || {});

  return (
    <div className="results-page">

      {/* Header */}
      <header className="results-header">
        <div className="container">
          <div className="results-header-inner">
            <div className="results-header-left">
              <button className="btn-secondary" onClick={() => navigate('/')}>
                <ArrowLeft size={14} /> Back
              </button>
              <div className="results-header-divider" />
              <span className="results-header-logo">Swiftly</span>
              <div className="results-header-divider" />
              <span className="results-header-title">Triage Results</span>
            </div>
            <div className="results-header-right">
              {mode === 'mock' && (
                <span className="status-badge mock">
                  <span className="status-dot" />
                  Mock mode
                </span>
              )}
              {status === 'success' && (
                <span className="status-badge success">
                  <span className="status-dot" />
                  Processed
                </span>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Customer bar */}
      <div className="customer-bar">
        <div className="container">
          <div className="customer-bar-inner">
            <div className="customer-field">
              <User size={13} color="var(--text-light)" />
              <span className="customer-field-label">Name</span>
              <span className="customer-field-value">{customerName}</span>
            </div>
            <div className="customer-separator" />
            <div className="customer-field">
              <Mail size={13} color="var(--text-light)" />
              <span className="customer-field-label">Email</span>
              <span className="customer-field-value">{customerEmail}</span>
            </div>
            <div className="customer-separator" />
            <div className="customer-field">
              <Phone size={13} color="var(--text-light)" />
              <span className="customer-field-label">Phone</span>
              <span className="customer-field-value">{customerPhone || '—'}</span>
            </div>
            <div className="customer-separator" />
            <div className="customer-field">
              <Globe size={13} color="var(--text-light)" />
              <span className="customer-field-label">Language</span>
              <span className="customer-field-value">{language || '—'}</span>
            </div>
          </div>
        </div>
      </div>

      <main style={{ flex: 1, padding: '0 0 0' }}>
        <div className="container">

          {/* Metric cards row */}
          <div className="metrics-section">
            <div className="metrics-row">

              <div className="metric-card">
                <div className="metric-card-label">
                  <Target size={12} /> Intent
                </div>
                <div className="metric-card-value">{intent || '—'}</div>
              </div>

              <div className="metric-card">
                <div className="metric-card-label">
                  <Zap size={12} /> Urgency
                </div>
                <div className="metric-card-value">
                  <UrgencyBadge urgency={urgency} />
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-card-label">
                  <BarChart2 size={12} /> Priority Score
                </div>
                <div className="metric-card-value large">
                  {priorityOutOfTen != null ? priorityOutOfTen.toFixed(1) : '—'}
                  <span style={{ fontSize: 13, color: 'var(--text-muted)', fontFamily: 'var(--font-sans)' }}>/10</span>
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-card-label">
                  <CheckCircle2 size={12} /> Confidence
                </div>
                <div className="metric-card-value large">
                  {confidence != null ? `${Math.round(confidence * 100)}%` : '—'}
                </div>
              </div>

              <div className="metric-card">
                <div className="metric-card-label">
                  <Building2 size={12} /> Department
                </div>
                <div className="metric-card-value">{department || '—'}</div>
              </div>

            </div>
          </div>

          {/* 3-column grid */}
          <div className="results-grid">

            {/* LEFT column */}
            <div className="results-col">

              {/* Routing card */}
              <div className="card">
                <div className="card-header">
                  <GitBranch size={14} className="card-header-icon" />
                  <span className="card-title">Routing</span>
                </div>
                <div className="card-body">
                  <div className="routing-dept">{department || 'Unassigned'}</div>
                  <div className="routing-sla">
                    <Clock size={12} />
                    SLA: {sla || '—'}
                  </div>
                  {routing_reason && (
                    <div className="routing-reason">{routing_reason}</div>
                  )}
                </div>
              </div>

              {/* Summary card */}
              <div className="card">
                <div className="card-header">
                  <FileText size={14} className="card-header-icon" />
                  <span className="card-title">AI Summary</span>
                </div>
                <div className="card-body">
                  <p className="summary-text">{summary || 'No summary generated.'}</p>
                </div>
              </div>

              {/* Scores card */}
              <div className="card">
                <div className="card-header">
                  <BarChart2 size={14} className="card-header-icon" />
                  <span className="card-title">Scores</span>
                </div>
                <div className="card-body">
                  <div className="score-item">
                    <div className="score-header">
                      <span className="score-label">Priority Score</span>
                      <span className="score-value">
                        {priorityOutOfTen != null ? `${priorityOutOfTen.toFixed(1)} / 10` : '—'}
                      </span>
                    </div>
                    <ScoreBar value={priorityOutOfTen || 0} max={10} color={priorityOutOfTen >= 7 ? 'amber' : ''} />
                  </div>
                  <div className="score-item">
                    <div className="score-header">
                      <span className="score-label">Confidence</span>
                      <span className="score-value">
                        {confidence != null ? `${Math.round(confidence * 100)}%` : '—'}
                      </span>
                    </div>
                    <ScoreBar value={confidencePct} max={100} color="green" />
                  </div>
                </div>
              </div>

            </div>

            {/* CENTER column */}
            <div className="results-col">

              {/* Suggested reply */}
              <div className="card reply-card">
                <div className="card-header">
                  <MessageSquare size={14} className="card-header-icon" />
                  <span className="card-title">Suggested Reply</span>
                </div>
                <div className="card-body">
                  <p className="reply-text">{suggested_reply || 'No reply generated.'}</p>
                </div>
              </div>

              {/* Original ticket */}
              <div className="card">
                <div className="card-header">
                  <FileText size={14} className="card-header-icon" />
                  <span className="card-title">Original Ticket</span>
                </div>
                <div className="card-body">
                  <p className="ticket-text">{ticket_text || '—'}</p>
                </div>
              </div>

            </div>

            {/* RIGHT column */}
            <div className="results-col">

              {/* Knowledge Base articles */}
              <div className="card">
                <div className="card-header">
                  <BookOpen size={14} className="card-header-icon" />
                  <span className="card-title">Knowledge Base</span>
                </div>
                <div className="card-body">
                  {articles.length === 0 ? (
                    <p style={{ fontSize: 12, color: 'var(--text-light)' }}>No articles retrieved.</p>
                  ) : (
                    <div className="article-list">
                      {articles.map((article, i) => {
                        const title = article.title || article.name || article.id || `Article ${i + 1}`;
                        const id    = article.id || article.article_id || '';
                        return (
                          <div className="article-item" key={i}>
                            <div className="article-title">{title}</div>
                            {id && <div className="article-id">#{id}</div>}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>

              {/* SLA card */}
              <div className="card">
                <div className="card-header">
                  <Clock size={14} className="card-header-icon" />
                  <span className="card-title">SLA Target</span>
                </div>
                <div className="card-body">
                  <div className="sla-display">
                    <div className="sla-time">{sla || '—'}</div>
                    <div className="sla-label">Response window</div>
                  </div>
                </div>
              </div>

            </div>

          </div>

          {/* JSON payload */}
          <div className="json-section">
            <button className="json-toggle" onClick={() => setJsonOpen(o => !o)}>
              {jsonOpen ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              <Hash size={12} />
              Raw JSON Payload
            </button>
            {jsonOpen && (
              <div className="json-block">
                <pre>{JSON.stringify(result, null, 2)}</pre>
              </div>
            )}
          </div>

        </div>
      </main>
    </div>
  );
}
