"""
rag_service.py

The RAG search service. Runs as a Container Instance on OCI.
agent.py → tools.py → POST /search → this service → Oracle 23ai

Run locally (mock mode, no OCI needed):
    USE_MOCK_RAG=true uvicorn rag_service:app --port 8001

Run for real (OCI + DB):
    uvicorn rag_service:app --host 0.0.0.0 --port 8001
"""

from __future__ import annotations
import os
import array
from fastapi import FastAPI
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv(override=True)

# ── request / response ──────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=3, ge=1, le=20)

class Hit(BaseModel):
    title:   str
    snippet: str    # maps to ArticleResult.content in tools.py
    score:   float  # similarity 0-1

class SearchResponse(BaseModel):
    hits: list[Hit]

# ── config ──────────────────────────────────────────────────────────────────
USE_MOCK    = os.getenv("USE_MOCK_RAG", "true").lower() == "true"
COMPARTMENT = os.getenv("OCI_COMPARTMENT_ID", "")
ENDPOINT    = os.getenv("OCI_ENDPOINT", "")
PROFILE     = os.getenv("OCI_CONFIG_PROFILE", "DEFAULT")
EMBED_MODEL = os.getenv("OCI_EMBED_MODEL_ID", "cohere.embed-english-v3.0")
MIN_SCORE   = float(os.getenv("RAG_MIN_SCORE", "0.4"))

_genai = None
_pool  = None

def _get_genai():
    global _genai
    if _genai is None:
        import oci
        config = {
            "user":        os.getenv("OCI_USER"),
            "fingerprint": os.getenv("OCI_FINGERPRINT"),
            "tenancy":     os.getenv("OCI_TENANCY"),
            "region":      os.getenv("OCI_REGION"),
            "key_content": os.getenv("OCI_KEY_CONTENT"),
        }
        oci.config.validate_config(config)
        _genai = oci.generative_ai_inference.GenerativeAiInferenceClient(
            config=config,
            service_endpoint=ENDPOINT,
        )
    return _genai

def _get_pool():
    global _pool
    if _pool is None:
        import oracledb
        _pool = oracledb.create_pool(
            user            = os.getenv("DB_USER"),
            password        = os.getenv("DB_PASSWORD"),
            dsn             = os.getenv("DB_DSN"),
            config_dir      = os.getenv("TNS_ADMIN"),
            wallet_location = os.getenv("TNS_ADMIN"),
            wallet_password = os.getenv("DB_WALLET_PASSWORD") or os.getenv("DB_PASSWORD"),
            min=1, max=4, increment=1,
        )
    return _pool

def _embed(text: str) -> list[float]:
    import oci
    client = _get_genai()
    details = oci.generative_ai_inference.models.EmbedTextDetails(
        inputs=[text],
        serving_mode=oci.generative_ai_inference.models.OnDemandServingMode(
            model_id=EMBED_MODEL),
        compartment_id=COMPARTMENT,
        input_type="SEARCH_QUERY",   # SEARCH_QUERY at request time
    )
    return client.embed_text(details).data.embeddings[0]

# ── retrieval ────────────────────────────────────────────────────────────────

def _search_real(query: str, top_k: int) -> list[Hit]:
    qvec = array.array("f", _embed(query))
    sql = """
        SELECT title, content,
               VECTOR_DISTANCE(embedding, :qv, COSINE) AS dist
        FROM   support_kb
        ORDER  BY dist
        FETCH FIRST :k ROWS ONLY
    """
    with _get_pool().acquire() as conn:
        cur = conn.cursor()
        cur.execute(sql, {"qv": qvec, "k": top_k})
        rows = cur.fetchall()

    hits = []
    for title, content, dist in rows:
        score = max(0.0, min(1.0, 1.0 - float(dist)))
        if score < MIN_SCORE:
            continue
        snippet = str(content).strip()
        if len(snippet) > 200:
            snippet = snippet[:197] + "..."
        hits.append(Hit(title=str(title), snippet=snippet,
                        score=round(score, 4)))
    return hits

# Mock: keyword match on canned rows — works with no OCI/DB at all
_MOCK = [
    # ── Billing Support ──────────────────────────────────────────────
    ("Duplicate charge resolved",
     "Customer was charged twice. Agent confirmed duplicate and issued refund within 3 days.",
     ["charged", "duplicate", "charge", "payment", "billing", "double charge", "double charged"]),

    ("Refund request process",
     "Refunds are processed within 5-7 business days. Submit request via billing portal with order ID.",
     ["refund", "money back", "reimbursement", "return payment", "get my money"]),

    ("Subscription cancellation and billing",
     "Cancel subscription anytime from Account > Billing. Access continues until end of billing period.",
     ["cancel", "cancellation", "cancel subscription", "stop billing", "unsubscribe"]),

    ("Invoice and payment history",
     "View all invoices and payment history under Account > Billing > Invoices.",
     ["invoice", "receipt", "payment history", "billing history", "statement"]),

    ("Failed payment resolution",
     "If payment fails: update card details, check bank limits, or contact billing team for manual processing.",
     ["failed payment", "payment failed", "declined", "card declined", "payment not going through"]),

    # ── Technical Support ─────────────────────────────────────────────
    ("App crash on file upload",
     "Customer reported crash on upload. Agent identified bug and escalated to engineering.",
     ["crash", "error", "bug", "upload", "broken", "app"]),

    ("Service outage troubleshooting",
     "During outages: check status page, clear cache, try incognito mode. Engineering team is notified automatically.",
     ["outage", "down", "service down", "not working", "site down", "platform down"]),

    ("500 error resolution",
     "500 errors indicate server issues. Screenshot the error, note the time, and contact technical support.",
     ["500 error", "server error", "internal error", "500", "error code"]),

    ("App performance issues",
     "For slow loading: clear browser cache, disable extensions, check internet connection, try different browser.",
     ["slow", "loading", "performance", "timeout", "not loading", "takes too long"]),

    ("Integration and API issues",
     "API errors: check authentication tokens, verify endpoint URLs, review rate limits in developer docs.",
     ["api", "integration", "webhook", "endpoint", "token", "api error"]),

    # ── Account Management ────────────────────────────────────────────
    ("Account locked after failed logins",
     "Account locked after 5 failed attempts. Use Forgot Password link or contact support to unlock.",
     ["locked", "locked out", "failed login", "too many attempts", "can't log in", "cannot log in"]),

    ("Account settings and preferences",
     "Update account settings at Profile > Settings. Change notifications, privacy, language, and security preferences.",
     ["account setting", "account settings", "change my account", "preferences",
      "profile settings", "update account", "modify account", "change profile"]),

    ("Password reset guide",
     "Reset password via login page > Forgot Password. Link expires in 30 minutes. Check spam folder.",
     ["password", "reset password", "forgot password", "change password", "password reset"]),

    ("Two-factor authentication setup",
     "Enable 2FA under Account > Security. Use authenticator app or SMS. Keep backup codes safe.",
     ["2fa", "two factor", "two-factor", "authenticator", "verification code", "otp"]),

    ("Email and username change",
     "Change email or username under Account > Profile. Verification required for email changes.",
     ["change email", "update email", "change username", "update profile", "email address"]),

    # ── Product & Sales ───────────────────────────────────────────────
    ("Plan comparison and upgrade",
     "Compare plans at pricing page. Upgrade anytime — prorated charges apply. Downgrade at billing cycle end.",
     ["plan", "upgrade", "pricing", "pro plan", "premium", "subscription plan", "compare plans"]),

    ("Feature availability by plan",
     "Feature availability depends on plan tier. Check feature matrix at docs or contact sales for enterprise.",
     ["feature", "does it support", "can i", "is it available", "feature request", "how do i"]),

    ("Order delivery and tracking",
     "Track orders via confirmation email link. Standard delivery 3-5 days, express 1-2 days.",
     ["delivery", "shipping", "track", "order", "where is my order", "tracking number"]),

    ("Order not arrived",
     "If order overdue: check tracking link, allow 2 extra days, contact support with order ID for investigation.",
     ["never received", "not received", "never arrived", "didn't receive", "not delivered", "order never"]),

    ("Change delivery address",
     "Change delivery address before dispatch via Orders > Edit. After dispatch contact support immediately.",
     ["change address", "delivery address", "update address", "wrong address", "address change"]),

    # ── Security & Trust ──────────────────────────────────────────────
    ("Data breach investigation procedure",
     "Immediate steps: isolate affected systems, notify security team, preserve logs, assess scope of breach.",
     ["breach", "data breach", "data leak", "compromised", "security incident", "investigation"]),

    ("Account takeover response",
     "If unauthorized access detected: lock account immediately, reset credentials, review login history.",
     ["hacked", "hack", "unauthorized", "account takeover", "suspicious login", "someone logged in"]),

    ("Fraud detection and response",
     "Unauthorized charges: freeze account, reverse transactions, file fraud report, notify customer.",
     ["fraud", "unauthorized charge", "stolen card", "card cloned", "phishing", "scam"]),

    ("Data protection and GDPR compliance",
     "For data protection requests or GDPR violations: escalate to DPO within 24 hours.",
     ["gdpr", "data protection", "regulatory", "personal data", "privacy", "data request"]),

    ("Suspicious activity report",
     "Report suspicious activity immediately. Security team investigates within 1 hour for critical cases.",
     ["suspicious", "strange activity", "unknown device", "unrecognized login", "malware", "ransomware"]),

    # ── Customer Relations / Escalations ─────────────────────────────
    ("Escalation process for unresolved issues",
     "If issue unresolved after 3 contacts: escalate to Customer Relations. Manager review within 4 hours.",
     ["escalate", "speak to manager", "supervisor", "third time", "still not resolved",
      "no one helps", "already contacted", "unresolved"]),

    ("Customer complaint handling",
     "Formal complaints reviewed by Customer Relations within 1 business day. Response guaranteed in writing.",
     ["complaint", "formal complaint", "dissatisfied", "poor service", "unacceptable"]),

    # ── General Support ───────────────────────────────────────────────
    ("Getting started guide",
     "New to the platform? Start at Help Center > Getting Started for setup guides and video tutorials.",
     ["getting started", "how to start", "new user", "setup guide", "tutorial", "help"]),

    ("Contact support options",
     "Reach support via live chat, email, or phone. Live chat available 9am-6pm Mon-Fri.",
     ["contact support", "how to contact", "reach support", "support hours", "phone number"]),
]

def _search_mock(query: str, top_k: int) -> list[Hit]:
    lowered = query.lower()
    scored = []
    for title, snippet, keywords in _MOCK:
        hits = sum(1 for k in keywords if k in lowered)
        if hits:
            scored.append(Hit(title=title, snippet=snippet,
                              score=round(min(0.5 + hits * 0.1, 0.99), 4)))
    scored.sort(key=lambda h: h.score, reverse=True)
    return scored[:top_k]  # ← sin fallback — devuelve vacío si nada matchea


# ── app ──────────────────────────────────────────────────────────────────────
app = FastAPI(title="RAG Search Service")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "mock" if USE_MOCK else "real"}

@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest):
    hits = _search_mock(req.query, req.top_k) if USE_MOCK \
        else _search_real(req.query, req.top_k)
    return SearchResponse(hits=hits)