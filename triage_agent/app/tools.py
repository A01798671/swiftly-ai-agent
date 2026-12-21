"""
tools.py
Real tool implementations.

Each function here is a DROP-IN REPLACEMENT for its mock counterpart.
Teammates: fill in your implementation inside the function body.
Keep the function signature and return type IDENTICAL to the mock.

To activate a real tool, set the corresponding env var to "true":
  USE_REAL_CLASSIFIER=true
  USE_REAL_URGENCY=true
  USE_REAL_RAG=true
  USE_REAL_ROUTER=true
  USE_REAL_LLM_SUMMARY=true

The orchestrator (agent.py) will automatically pick the real tool.
"""

"""
tools.py
Real tool implementations connected to LLM.py and classifier.py
"""
import json
from app.schemas import (
    ClassificationResult,
    UrgencyResult,
    RAGResult,
    ArticleResult,
    RoutingResult,
    ReportResult,
)
from app.utils import normalise_priority_score
from app.config import (
    OCI_COMPARTMENT_ID,
    OCI_MODEL_ID,
    OCI_CONFIG_PROFILE,
)

# ── Import your modules ───────────────────
from app.LLM import open_llm_client, call_llm_model, generate_summary, _make_llm_complete
from app.Classifier import Classifier, DEPARTMENT_MAP, SLA_MAP, URGENCY_LEVELS, INTENT_KEYWORDS

CATEGORY_URGENCY = {
    "order":    "Medium",
    "account":  "High",
    "security": "Critical",
    "billing":  "Medium",
    "refund":   "Medium",
    "technical":"High",
    "general":  "Low",
}

# ── Shared client (one per process) ──────
_client = None

def _get_client():
    global _client
    if _client is None:
        _client = open_llm_client()
    return _client

# ── Shared classifier cache ───────────────
_clf_cache: dict = {}
def _run_classifier(ticket_text: str) -> dict:
    global _clf_cache
    client = _get_client()
    clf    = Classifier(llm_complete=_make_llm_complete(client))
    _clf_cache[ticket_text] = clf.classify(ticket_text)
    return _clf_cache[ticket_text]

# ── 1. real_classify_intent ───────────────
def real_classify_intent(ticket_text: str) -> ClassificationResult:
    result = _run_classifier(ticket_text)
    low    = ticket_text.lower()

    # Count keyword matches per intent
    scores = {
        intent: sum(1 for kw in kws if kw in low)
        for intent, kws in INTENT_KEYWORDS.items()
        if kws
    }

    total_matches = sum(scores.values())
    top_matches   = max(scores.values(), default=0)

    if total_matches == 0:
        confidence = 0.65
    else:
        dominance  = top_matches / total_matches
        confidence = round(0.60 + dominance * 0.37, 2)
        confidence = min(confidence, 0.97)

    return ClassificationResult(
        intent      = result["intent"],
        language    = "English",
        confidence  = confidence,
        sub_intents = [],
    )


# ── 2. real_detect_urgency ────────────────
def real_detect_urgency(ticket_text: str) -> UrgencyResult:
    client = _get_client()
    prompt = (
        "You are a support triage urgency detector. "
        "Analyse the ticket and respond ONLY with a JSON object:\n"
        '{"urgency": "<Critical|High|Medium|Low|Very Low>", '
        '"priority_score": <0.0-10.0>, '
        '"urgency_signals": ["<word or phrase that drove the score>"]}\n\n'
        "Criteria:\n"
        "- Critical: security breach, full outage, immediate financial harm\n"
        "- High: locked out, duplicate charge, blocked workflow\n"
        "- Medium: partial issue, workaround available\n"
        "- Low: general question, no time pressure\n"
        "- Very Low: feedback, feature request, FYI\n\n"
        f"Ticket: {ticket_text}"
    )
    raw = call_llm_model(client, prompt, max_tokens=80)

    try:
        clean = raw.strip().replace("```json", "").replace("```", "")
        data  = json.loads(clean[clean.find("{"):clean.rfind("}")+1])
        return UrgencyResult(
            urgency         = data.get("urgency", "Medium"),
            priority_score  = normalise_priority_score(data.get("priority_score", 0.5)),
            urgency_signals = data.get("urgency_signals", []),
        )
    except Exception:
        return UrgencyResult(urgency="Medium", priority_score=0.5, urgency_signals=[])


# ── 3. real_retrieve_help_articles ────────
# RAG is not available yet — mock stays active (USE_REAL_RAG=false)
# When RAG is ready, connect it here following the pattern in tools.py comments.
def real_retrieve_help_articles(ticket_text: str) -> RAGResult:
    import httpx
    from app.config import RAG_ENDPOINT, RAG_TOP_K, RAG_MIN_SCORE

    query = (ticket_text or "").strip()
    if not query:
        return RAGResult(articles=[], query_used="")

    try:
        resp = httpx.post(
            f"{RAG_ENDPOINT}/search",
            json={"query": query, "top_k": RAG_TOP_K},
            timeout=10.0,
        )
        resp.raise_for_status()
        hits = resp.json().get("hits", [])
    except Exception as exc:
        # agent.py safe_call handles this — log and let it fall back
        raise RuntimeError(f"RAG service unreachable at {RAG_ENDPOINT}: {exc}")

    articles = []
    for h in hits:
        score    = float(h.get("score", 0.0))
        if score < RAG_MIN_SCORE:
            continue
        content  = (h.get("snippet") or h.get("content") or "").strip()
        category = h.get("category", "general").lower()
        urgency  = CATEGORY_URGENCY.get(category, "Medium")
        if len(content) > 200:
            content = content[:197] + "..."
        articles.append(ArticleResult(
            title   = h.get("title", "Untitled"),
            content = content,
            score   = round(score, 4),
            urgency = urgency,          
        ))

    articles.sort(key=lambda a: a.score, reverse=True)
    return RAGResult(articles=articles[:RAG_TOP_K], query_used=query[:120])

# ── 4. real_route_to_department ───────────
def real_route_to_department(intent: str, urgency: str) -> RoutingResult:
    intent_key = intent.split("/")[0].strip().split()[0]
    department = DEPARTMENT_MAP.get(intent_key, "General Support Team")
    sla        = SLA_MAP.get(urgency, "Respond within 8 hours")

    return RoutingResult(
        department    = department,
        sla           = sla,
        routing_reason= f"Routed to {department} based on '{intent}' intent.",
        confidence    = 0.95,
    )


# ── 5. real_generate_triage_report ────────
def real_generate_triage_report(
    ticket_text: str,
    intent: str,
    urgency: str,
    articles: list[ArticleResult],
    department: str,
    sla: str,
) -> ReportResult:
    client  = _get_client()
    summary = generate_summary(ticket_text, client)   # rule-based, fast

    article_titles = ", ".join(a.title for a in articles[:2]) if articles else "none"

    prompt = (
        f"You are a professional customer support agent for the {department} team.\n"
        f"Ticket summary : \"{summary}\"\n"
        f"Intent         : {intent}\n"
        f"Urgency        : {urgency}\n"
        f"SLA            : {sla}\n"
        f"Related articles: {article_titles}\n\n"
        f"Write a professional, empathetic suggested reply (3-4 sentences):\n"
        f"- Acknowledge the issue.\n"
        f"- Confirm it has been routed to {department}.\n"
        f"- Set the response time expectation ({sla}).\n"
        f"- Do NOT resolve the issue, only acknowledge.\n"
        f"Reply with only the message for the customer."
    )
    suggested_reply = call_llm_model(client, prompt, max_tokens=250)

    return ReportResult(
        summary        = summary,
        suggested_reply= suggested_reply,
        confidence     = 0.90,
    )