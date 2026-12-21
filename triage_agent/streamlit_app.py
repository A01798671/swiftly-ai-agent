"""
streamlit_app.py  —  Page 1: Submit Ticket
Clean, cream-toned professional design using Streamlit + Lucide icons via HTML.
"""
import streamlit as st

st.set_page_config(
    page_title="TriageAI · Submit Ticket",
    page_icon="assets/icon.png" if False else "🎫",
    layout="centered",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&family=Geist:wght@300;400;500;600&display=swap');

:root {
    --bg:         #f5f0e8;
    --surface:    #faf7f2;
    --border:     #e0d8cc;
    --border-dark:#c8bfb0;
    --accent:     #1a1a1a;
    --accent-soft:#3d3530;
    --text:       #1a1a1a;
    --muted:      #7a7060;
    --muted-light:#a89f94;
    --tag-bg:     #ede8e0;
    --success:    #2d6a4f;
    --error:      #9b2335;
}

html, body, [data-testid="stAppViewContainer"],
[data-testid="stApp"] {
    background-color: var(--bg) !important;
    font-family: 'Geist', sans-serif !important;
    color: var(--text) !important;
}

[data-testid="stMain"] { background-color: var(--bg) !important; }
[data-testid="stHeader"] { background-color: var(--bg) !important; }
[data-testid="stSidebar"] {
    background-color: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}

#MainMenu, footer { visibility: hidden; }

/* Typography */
h1, h2, h3 {
    font-family: 'Instrument Serif', serif !important;
    color: var(--text) !important;
    font-weight: 400 !important;
}

p, div, span, label {
    font-family: 'Geist', sans-serif !important;
    color: var(--text) !important;
}

/* Labels */
[data-testid="stWidgetLabel"] p,
label {
    font-family: 'Geist', sans-serif !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.09em !important;
    text-transform: uppercase !important;
    color: var(--muted) !important;
}

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    background-color: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'Geist', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 0.85rem !important;
    box-shadow: none !important;
    transition: border-color 0.18s ease !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stNumberInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(26,26,26,0.08) !important;
    outline: none !important;
}
[data-testid="stTextArea"] textarea {
    resize: vertical !important;
}

/* Button */
[data-testid="stButton"] > button {
    background-color: var(--accent) !important;
    color: #faf7f2 !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Geist', sans-serif !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.04em !important;
    padding: 0.65rem 1.8rem !important;
    transition: background 0.18s ease, transform 0.12s ease !important;
    cursor: pointer !important;
}
[data-testid="stButton"] > button:hover {
    background-color: var(--accent-soft) !important;
    transform: translateY(-1px) !important;
}
[data-testid="stButton"] > button:active {
    transform: translateY(0) !important;
}

/* Divider */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1.5rem 0 !important;
}

/* Alerts */
[data-testid="stAlert"] {
    background-color: var(--surface) !important;
    border-radius: 8px !important;
    border: 1.5px solid var(--border) !important;
    font-family: 'Geist', sans-serif !important;
}

/* Number input spinner buttons */
[data-testid="stNumberInput"] button {
    background: var(--tag-bg) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
}

/* Remove padding top */
.block-container { padding-top: 2.5rem !important; }

/* Custom components */
.page-eyebrow {
    font-family: 'Geist', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.6rem;
}
.page-title {
    font-family: 'Instrument Serif', serif;
    font-size: 2.8rem;
    font-weight: 400;
    line-height: 1.1;
    color: var(--text);
    margin-bottom: 0.5rem;
}
.page-title em {
    font-style: italic;
    color: var(--muted);
}
.page-sub {
    font-size: 0.95rem;
    color: var(--muted);
    line-height: 1.6;
    max-width: 480px;
    margin-bottom: 2.4rem;
}

.step-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0.5rem;
    margin-bottom: 2rem;
}
.step-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.8rem 0.6rem;
    text-align: center;
}
.step-icon {
    width: 20px;
    height: 20px;
    stroke: var(--muted);
    margin: 0 auto 0.4rem;
    display: block;
}
.step-label {
    font-size: 0.68rem;
    color: var(--muted);
    font-weight: 500;
    letter-spacing: 0.03em;
    line-height: 1.3;
}

.form-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 1.2rem;
}
.form-section-title {
    font-family: 'Instrument Serif', serif;
    font-size: 1.1rem;
    font-weight: 400;
    color: var(--text);
    margin-bottom: 1.2rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.section-icon {
    width: 16px;
    height: 16px;
    stroke: var(--muted);
    display: inline-block;
    vertical-align: middle;
    margin-right: 0.3rem;
}
</style>
""", unsafe_allow_html=True)

# ── SVG icon helper ────────────────────────────────────────────────────────
def icon(name: str, size: int = 16, stroke: str = "currentColor") -> str:
    icons = {
        "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
        "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.15 13a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.07 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>',
        "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
        "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
        "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
        "git-branch": '<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
        "file-text": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
        "message-square": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
        "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
        "calendar": '<rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/>',
    }
    d = icons.get(name, "")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'

# ── Hero ───────────────────────────────────────────────────────────────────
st.markdown('<div class="page-eyebrow">Customer Support Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="page-title">Submit a support<br><em>ticket</em></div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Our AI pipeline classifies your request, detects urgency, and routes it to the right team — instantly.</div>', unsafe_allow_html=True)
from app.config import pipeline_mode
if pipeline_mode() == "mock":
    st.info("Running in mock mode: local keyword tools, no Oracle Cloud or external APIs.")

# Pipeline steps
steps = [
    ("tag",          "Intent\nClassification"),
    ("zap",          "Urgency\nDetection"),
    ("search",       "Knowledge\nRetrieval"),
    ("git-branch",   "Department\nRouting"),
    ("message-square","Summary\n& Reply"),
]
step_html = '<div class="step-grid">'
for ico, label in steps:
    step_html += f'''
    <div class="step-item">
      <div style="display:flex;justify-content:center;margin-bottom:0.4rem">{icon(ico, 18, "#7a7060")}</div>
      <div class="step-label">{label.replace(chr(10), "<br>")}</div>
    </div>'''
step_html += '</div>'
st.markdown(step_html, unsafe_allow_html=True)

# ── Customer Details ───────────────────────────────────────────────────────
st.markdown(f'<div class="form-card">', unsafe_allow_html=True)
st.markdown(f'<div class="form-section-title">{icon("user", 16, "#7a7060")} &nbsp; Customer Details</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

with st.container():
    st.markdown('<div style="background:var(--surface,#faf7f2);border:1px solid var(--border,#e0d8cc);border-radius:12px;padding:1.8rem;margin-bottom:1rem">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        name  = st.text_input("Full Name",     placeholder="John Smith")
        email = st.text_input("Email Address", placeholder="john@company.com")
    with c2:
        age   = st.number_input("Age", min_value=1, max_value=120, value=None, placeholder="34")
        phone = st.text_input("Phone Number",  placeholder="+1 555 123 4567")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Issue Description ──────────────────────────────────────────────────────
st.markdown('<div style="background:var(--surface,#faf7f2);border:1px solid var(--border,#e0d8cc);border-radius:12px;padding:1.8rem;margin-bottom:1.4rem">', unsafe_allow_html=True)
st.markdown(f'<div class="form-section-title">{icon("file-text", 16, "#7a7060")} &nbsp; Describe Your Issue</div>', unsafe_allow_html=True)
ticket_text = st.text_area(
    "",
    placeholder="Please describe your issue in as much detail as possible...",
    height=140,
    label_visibility="collapsed",
)
st.markdown('</div>', unsafe_allow_html=True)

# ── Submit ─────────────────────────────────────────────────────────────────
col_btn, col_note = st.columns([1, 2])
with col_btn:
    submit = st.button("Submit Ticket", type="primary", use_container_width=True)
with col_note:
    st.markdown('<div style="font-size:0.8rem;color:#a89f94;padding-top:0.7rem">Your ticket will be processed instantly by our AI triage system.</div>', unsafe_allow_html=True)

if submit:
    missing = []
    if not name.strip():        missing.append("Full Name")
    if not email.strip():       missing.append("Email")
    if not ticket_text.strip(): missing.append("Issue description")
    if missing:
        st.error(f"Please complete: {', '.join(missing)}")
        st.stop()

    st.session_state["ticket"]    = ticket_text.strip()
    st.session_state["customer"]  = {
        "name": name.strip(), "email": email.strip(),
        "age": age, "phone": phone.strip() or "—",
    }
    st.session_state["submitted"] = True
    st.switch_page("pages/2_Results.py")