"""
pages/2_Results.py  —  Page 2: Triage Results
Clean cream design, Lucide icons, no emojis.
"""
import json
import streamlit as st
from app.agent import run_triage

st.set_page_config(
    page_title="TriageAI · Results",
    page_icon="📊",
    layout="wide",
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
    --success-bg: #eaf4ee;
    --warning:    #7a4f1a;
    --warning-bg: #fdf3e3;
    --danger:     #9b2335;
    --danger-bg:  #faeaec;
    --info:       #1a3d6a;
    --info-bg:    #e8eff8;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: var(--bg) !important;
    font-family: 'Geist', sans-serif !important;
    color: var(--text) !important;
}
[data-testid="stMain"]   { background-color: var(--bg) !important; }
[data-testid="stHeader"] { background-color: var(--bg) !important; }
[data-testid="stSidebar"] {
    background-color: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}

#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2rem !important; }

h1,h2,h3 {
    font-family: 'Instrument Serif', serif !important;
    color: var(--text) !important;
    font-weight: 400 !important;
}
p, div, span { font-family: 'Geist', sans-serif !important; }

[data-testid="stButton"] > button {
    background-color: var(--surface) !important;
    color: var(--text) !important;
    border: 1.5px solid var(--border-dark) !important;
    border-radius: 8px !important;
    font-family: 'Geist', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.15s ease !important;
}
[data-testid="stButton"] > button:hover {
    background-color: var(--tag-bg) !important;
    border-color: var(--accent) !important;
}
[data-testid="stButton"] > button[kind="primary"] {
    background-color: var(--accent) !important;
    color: var(--surface) !important;
    border-color: var(--accent) !important;
}

[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 1rem 1.1rem !important;
}
[data-testid="stMetricLabel"] {
    font-family: 'Geist', sans-serif !important;
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.09em !important;
    text-transform: uppercase !important;
    color: var(--muted) !important;
}
[data-testid="stMetricValue"] {
    font-family: 'Instrument Serif', serif !important;
    font-size: 1.25rem !important;
    font-weight: 400 !important;
    color: var(--text) !important;
}

[data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 1.2rem 0 !important; }

/* Cards */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.4rem;
    margin-bottom: 1rem;
}
.card-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.9rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.card-body {
    font-size: 0.9rem;
    line-height: 1.65;
    color: var(--text);
}

/* Customer bar */
.customer-bar {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.9rem 1.3rem;
    display: flex;
    align-items: center;
    gap: 2rem;
    flex-wrap: wrap;
    margin-bottom: 1.4rem;
}
.cbar-item {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.85rem;
    color: var(--muted);
}
.cbar-val { color: var(--text); font-weight: 500; }

/* Badge */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 0.25rem 0.65rem;
    font-family: 'Geist', sans-serif;
}
.badge-critical { background: var(--danger-bg);  color: var(--danger);  border: 1px solid #f0c4c9; }
.badge-high     { background: var(--warning-bg); color: var(--warning); border: 1px solid #f5ddb8; }
.badge-medium   { background: var(--info-bg);    color: var(--info);    border: 1px solid #c2d4eb; }
.badge-low      { background: var(--success-bg); color: var(--success); border: 1px solid #b8ddc5; }

/* Score bar */
.score-wrap { margin-top: 0.2rem; }
.score-num  { font-family: 'Instrument Serif', serif; font-size: 1.6rem; color: var(--text); line-height: 1; margin-bottom: 0.4rem; }
.score-bar-bg   { height: 4px; background: var(--border); border-radius: 999px; }
.score-bar-fill { height: 4px; border-radius: 999px; background: var(--accent); }
.score-sub  { font-size: 0.72rem; color: var(--muted); margin-top: 0.3rem; }

/* Reply box */
.reply-box {
    background: var(--bg);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 0 8px 8px 0;
    padding: 1.1rem 1.3rem;
    font-size: 0.9rem;
    line-height: 1.7;
    color: var(--text);
    font-style: italic;
}

/* Article row */
.article-row {
    padding: 0.9rem 0;
    border-bottom: 1px solid var(--border);
}
.article-row:last-child { border-bottom: none; }
.article-title { font-size: 0.88rem; font-weight: 600; color: var(--text); margin-bottom: 0.25rem; }
.article-body  { font-size: 0.8rem; color: var(--muted); line-height: 1.5; }
.article-score-pill {
    display: inline-block;
    background: var(--tag-bg);
    border-radius: 4px;
    font-size: 0.68rem;
    font-weight: 600;
    color: var(--muted);
    padding: 0.15rem 0.45rem;
    font-family: 'Geist Mono', monospace;
    float: right;
    margin-top: 2px;
}

/* Status pill */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 0.3rem 0.7rem;
    border-radius: 6px;
}
.status-success { background: var(--success-bg); color: var(--success); border: 1px solid #b8ddc5; }
.status-partial { background: var(--warning-bg); color: var(--warning); border: 1px solid #f5ddb8; }
.status-error   { background: var(--danger-bg);  color: var(--danger);  border: 1px solid #f0c4c9; }

/* Routing KV */
.kv-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; }
.kv-item {}
.kv-key { font-size: 0.68rem; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase; color: var(--muted); margin-bottom: 0.2rem; }
.kv-val { font-size: 0.9rem; color: var(--text); font-weight: 500; }

.page-title-sm {
    font-family: 'Instrument Serif', serif;
    font-size: 1.6rem;
    font-weight: 400;
    color: var(--text);
}
</style>
""", unsafe_allow_html=True)

# ── Icon helper ────────────────────────────────────────────────────────────
def icon(name: str, size: int = 14, color: str = "#7a7060") -> str:
    icons = {
        "user":         '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        "mail":         '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
        "phone":        '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.15 13a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.07 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>',
        "globe":        '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
        "arrow-left":   '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
        "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
        "alert-tri":    '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
        "x-circle":     '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
        "git-branch":   '<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
        "file-text":    '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
        "message-sq":   '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
        "book-open":    '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
        "bar-chart":    '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
        "clock":        '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
        "code":         '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
        "shield":       '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
        "zap":          '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    }
    d = icons.get(name, "")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;flex-shrink:0">{d}</svg>'

def badge_html(level: str) -> str:
    cls = {"Critical":"badge-critical","High":"badge-high","Medium":"badge-medium","Low":"badge-low"}.get(level,"badge-medium")
    dot_color = {"Critical":"#9b2335","High":"#7a4f1a","Medium":"#1a3d6a","Low":"#2d6a4f"}.get(level,"#1a3d6a")
    return f'<span class="badge {cls}"><span style="width:5px;height:5px;border-radius:50%;background:{dot_color};display:inline-block"></span>{level}</span>'

def score_bar_html(value: float, label: str) -> str:
    pct = int(value * 100)
    return f"""
    <div class="score-wrap">
      <div class="score-num">{pct}<span style="font-size:1rem;color:var(--muted)">%</span></div>
      <div class="score-bar-bg"><div class="score-bar-fill" style="width:{pct}%"></div></div>
      <div class="score-sub">{label}</div>
    </div>"""

# ── Guard ──────────────────────────────────────────────────────────────────
if not st.session_state.get("submitted"):
    st.warning("No ticket submitted. Please go back and fill in the form.")
    if st.button("Back to form"):
        st.switch_page("streamlit_app.py")
    st.stop()

# ── Run triage ─────────────────────────────────────────────────────────────
if "result" not in st.session_state:
    with st.spinner("Processing ticket..."):
        st.session_state["result"] = run_triage(st.session_state["ticket"])

result   = st.session_state["result"]
customer = st.session_state.get("customer", {})
if result.get("mode") == "mock":
    st.info("Running in mock mode: local keyword tools, no Oracle Cloud or external APIs.")

# ── Top nav ────────────────────────────────────────────────────────────────
nav_l, nav_m, nav_r = st.columns([1, 3, 1])
with nav_l:
    if st.button(f"Back to form"):
        for k in ["submitted", "result", "ticket", "customer"]:
            st.session_state.pop(k, None)
        st.switch_page("streamlit_app.py")
with nav_m:
    st.markdown('<div class="page-title-sm">Triage Results</div>', unsafe_allow_html=True)
with nav_r:
    s   = result.get("status", "unknown")
    cls = {"success":"status-success","partial":"status-partial"}.get(s,"status-error")
    ico = {"success":"check-circle","partial":"alert-tri"}.get(s,"x-circle")
    lbl = {"success":"Completed","partial":"Partial"}.get(s,"Error")
    st.markdown(f'<div style="text-align:right;padding-top:0.3rem"><span class="status-pill {cls}">{icon(ico,12)}&nbsp;{lbl}</span></div>', unsafe_allow_html=True)

# ── Customer bar ───────────────────────────────────────────────────────────
st.markdown(f"""
<div class="customer-bar">
  <div class="cbar-item">{icon("user",14)} <span class="cbar-val">{customer.get("name","—")}</span></div>
  <div class="cbar-item">{icon("mail",14)} <span class="cbar-val">{customer.get("email","—")}</span></div>
  <div class="cbar-item">{icon("phone",14)} <span class="cbar-val">{customer.get("phone","—")}</span></div>
  <div class="cbar-item">{icon("globe",14)} <span class="cbar-val">{result.get("language","—")}</span></div>
  <div style="margin-left:auto;display:flex;align-items:center;gap:0.6rem">
    {badge_html(result.get("urgency","Medium"))}
  </div>
</div>
""", unsafe_allow_html=True)

# ── Metrics ────────────────────────────────────────────────────────────────
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Intent",         result["intent"])
m2.metric("Urgency",        result["urgency"])
m3.metric("Priority",       f"{result['priority_score']:.0%}")
m4.metric("Confidence",     f"{result['confidence']:.0%}")
m5.metric("Department",     result["department"])

st.markdown("<br>", unsafe_allow_html=True)

# ── 3-column layout ────────────────────────────────────────────────────────
left, mid, right = st.columns([1.1, 1.1, 0.9])

with left:
    # Routing
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("git-branch",12)} Routing Decision</div>
      <div class="kv-grid">
        <div class="kv-item"><div class="kv-key">Department</div><div class="kv-val">{result["department"]}</div></div>
        <div class="kv-item"><div class="kv-key">SLA</div><div class="kv-val">{result["sla"]}</div></div>
      </div>
      <div style="margin-top:0.9rem;font-size:0.82rem;color:var(--muted);line-height:1.55">{result["routing_reason"]}</div>
    </div>
    """, unsafe_allow_html=True)

    # Summary
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("file-text",12)} AI Summary</div>
      <div class="card-body">{result["summary"]}</div>
    </div>
    """, unsafe_allow_html=True)

    # Scores
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("bar-chart",12)} Scores</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.2rem">
        {score_bar_html(result["priority_score"], "Priority Score")}
        {score_bar_html(result["confidence"], "Pipeline Confidence")}
      </div>
    </div>
    """, unsafe_allow_html=True)

with mid:
    # Suggested reply
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("message-sq",12)} Suggested Reply</div>
      <div class="reply-box">{result["suggested_reply"]}</div>
    </div>
    """, unsafe_allow_html=True)

    # Original ticket
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("clock",12)} Original Ticket</div>
      <div style="font-size:0.88rem;color:var(--muted);line-height:1.65">{result["ticket_text"]}</div>
    </div>
    """, unsafe_allow_html=True)

with right:
    # Articles
    articles = result.get("retrieved_articles", [])
    art_html = f'<div class="card"><div class="card-label">{icon("book-open",12)} Knowledge Base</div>'
    if articles:
        for art in articles:
            art_html += f"""
            <div class="article-row">
              <div class="article-title">{art["title"]} <span class="article-score-pill">{art["score"]:.0%}</span></div>
              <div class="article-body">{art["content"]}</div>
            </div>"""
    else:
        art_html += '<div style="font-size:0.85rem;color:var(--muted)">No articles found.</div>'
    art_html += '</div>'
    st.markdown(art_html, unsafe_allow_html=True)

    # SLA card
    st.markdown(f"""
    <div class="card">
      <div class="card-label">{icon("shield",12)} SLA Commitment</div>
      <div style="font-family:Instrument Serif,serif;font-size:1.1rem;color:var(--text);margin-bottom:0.3rem">{result["sla"]}</div>
      <div style="font-size:0.8rem;color:var(--muted)">Assigned to {result["department"]}</div>
    </div>
    """, unsafe_allow_html=True)

# ── JSON payload ───────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
with st.expander(f"Full JSON Payload"):
    st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")