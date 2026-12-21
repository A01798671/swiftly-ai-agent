import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Send, Lock, CircleAlert } from 'lucide-react';
import '../submit-page.css';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export default function SubmitTicket() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: '', email: '', age: '', phone: '', ticket_text: '',
  });
  const [errors, setErrors]   = useState({});
  const [loading, setLoading] = useState(false);
  const [apiError, setApiError] = useState('');
  const [mode, setMode] = useState('');

  useEffect(() => {
    let cancelled = false;
    fetch(`${API_BASE}/health`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!cancelled && data?.mode) setMode(data.mode);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, []);

  function handleChange(e) {
    const { name, value } = e.target;
    setForm(prev => ({ ...prev, [name]: value }));
    if (errors[name]) setErrors(prev => ({ ...prev, [name]: '' }));
  }

  function validate() {
    const next = {};
    if (!form.name.trim())        next.name        = 'Full name is required.';
    if (!form.email.trim())       next.email       = 'Email address is required.';
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email))
                                  next.email       = 'Enter a valid email address.';
    if (!form.ticket_text.trim()) next.ticket_text = 'Please describe your issue.';
    return next;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const errs = validate();
    if (Object.keys(errs).length) { setErrors(errs); return; }
    setLoading(true);
    setApiError('');
    try {
      const res = await fetch(`${API_BASE}/triage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ticket_text: form.ticket_text,
          name:        form.name,
          email:       form.email,
          age:         form.age  ? Number(form.age) : undefined,
          phone:       form.phone || undefined,
        }),
      });
      if (!res.ok) throw new Error(`Server error: ${res.status}`);
      const data = await res.json();
      navigate('/results', { state: { result: data } });
    } catch (err) {
      setApiError(err.message || 'Something went wrong. Please try again.');
      setLoading(false);
    }
  }

  return (
    <div className="page-wrapper">

      {/* Loading overlay */}
      {loading && (
        <div className="loading-overlay">
          <div className="loading-spinner-lg" />
          <div className="loading-text">Processing your ticket</div>
          <div className="loading-sub">Running AI pipeline — this takes a few seconds</div>
        </div>
      )}

      {/* Header with logo on the left */}
      <header className="header">
        <div className="container">
          <div className="header-inner">
            <img
              src="/swiftly_nobg.svg"
              alt="Swiftly"
              className="logo-img"
            />
            {mode === 'mock' && (
              <span className="mode-badge">Mock mode</span>
            )}
          </div>
        </div>
      </header>

      {/* Page content — centered */}
      <main className="submit-page-content">
        <div className="submit-center">

          <h2 className="page-title">Submit a support ticket</h2>
          <p className="page-subtitle">
            Describe your issue and our AI will route it to the right team instantly.
          </p>

          {/* API error */}
          {apiError && (
            <div className="api-error-banner">
              <CircleAlert size={14} />
              {apiError}
            </div>
          )}

          {/* Form */}
          <form className="form-card" onSubmit={handleSubmit} noValidate>

            <div className="form-section-title">Customer Information</div>

            <div className="form-grid">
              <div className="form-group">
                <label>Full Name <span className="required">*</span></label>
                <input
                  type="text" name="name" value={form.name}
                  onChange={handleChange} placeholder="Jane Smith"
                  className={errors.name ? 'error' : ''} autoComplete="name"
                />
                {errors.name && <span className="error-msg"><CircleAlert size={11} /> {errors.name}</span>}
              </div>

              <div className="form-group">
                <label>Email Address <span className="required">*</span></label>
                <input
                  type="email" name="email" value={form.email}
                  onChange={handleChange} placeholder="jane@example.com"
                  className={errors.email ? 'error' : ''} autoComplete="email"
                />
                {errors.email && <span className="error-msg"><CircleAlert size={11} /> {errors.email}</span>}
              </div>

              <div className="form-group">
                <label>Age</label>
                <input
                  type="number" name="age" value={form.age}
                  onChange={handleChange} placeholder="32" min="1" max="120"
                />
              </div>

              <div className="form-group">
                <label>Phone Number</label>
                <input
                  type="tel" name="phone" value={form.phone}
                  onChange={handleChange} placeholder="+1 (555) 000-0000"
                  autoComplete="tel"
                />
              </div>
            </div>

            <hr className="form-divider" />
            <div className="form-section-title">Issue Description</div>

            <div className="form-group" style={{ marginBottom: 8 }}>
              <label>Describe your issue <span className="required">*</span></label>
              <textarea
                name="ticket_text" value={form.ticket_text}
                onChange={handleChange} rows={5}
                placeholder="Please describe the issue you are experiencing in as much detail as possible..."
                className={errors.ticket_text ? 'error' : ''}
              />
              {errors.ticket_text && <span className="error-msg"><CircleAlert size={11} /> {errors.ticket_text}</span>}
              <div className="char-count">{form.ticket_text.length} characters</div>
            </div>

            <hr className="form-divider" />

            <div className="submit-row">
              <span className="submit-hint">
                <Lock size={12} />
                Your data is processed securely
              </span>
              <button type="submit" className="btn-primary" disabled={loading}>
                {loading
                  ? <><div className="spinner" /> Processing…</>
                  : <><Send size={15} /> Submit Ticket</>
                }
              </button>
            </div>

          </form>
        </div>
      </main>
    </div>
  );
}