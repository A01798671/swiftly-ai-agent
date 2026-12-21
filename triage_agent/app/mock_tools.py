"""
mock_tools.py

Deterministic mock implementations of every tool in the pipeline.

Purpose:
  - Let you test the full orchestration pipeline right now, before
    teammates deliver their real implementations.
  - Produce realistic-looking output so the Streamlit demo looks good.
  - Never make network calls, pure Python, always fast.

Replacement contract:
  Each function here has the SAME signature and return type as its
  real counterpart in tools.py.  To swap in a real tool, just change
  the import in agent.py (see the USE_REAL_* flags in config.py).
"""

import re
import random
from app.schemas import (
    ClassificationResult,
    UrgencyResult,
    RAGResult,
    ArticleResult,
    RoutingResult,
    ReportResult,
)

# Keyword tables: keeps mock logic transparent and easy to extend

_INTENT_KEYWORDS: dict[str, list[str]] = {
    "Billing / Account Access":  ["charged", "charge", "payment", "invoice", "bill",
                                   "locked", "lock", "account", "refund", "duplicate",
                                   "overcharged", "subscription", "cancel"],
    "Technical Support":         ["error", "bug", "crash", "not working", "broken",
                                   "issue", "problem", "fail", "exception", "timeout",
                                   "slow", "performance", "loading", "404", "500"],
    "Shipping / Delivery":       ["shipping", "delivery", "package", "order", "track",
                                   "dispatch", "courier", "arrived", "lost", "missing"],
    "Product / Feature Request": ["feature", "request", "suggestion", "wish", "want",
                                   "add", "improve", "enhancement", "roadmap"],
    "Account Management":        ["password", "email", "profile", "username", "login",
                                   "sign in", "2fa", "two-factor", "verify", "update"],
    "General Support":           [],  # catch-all
}

_URGENCY_SIGNALS: dict[str, list[str]] = {
    "Critical": ["urgent", "asap", "immediately", "emergency", "critical",
                 "right now", "cannot wait", "system down", "outage"],
    "High":     ["urgently", "as soon as possible", "locked out", "blocked",
                 "charged twice", "duplicate charge", "need this fixed", "important"],
    "Medium":   ["soon", "please", "help", "issue", "problem", "not working"],
    "Low":      ["question", "wondering", "curious", "when possible", "feedback"],
}

_LANGUAGE_HINTS: dict[str, list[str]] = {
    "Spanish":    ["hola", "gracias", "necesito", "cobrado", "reembolso", "cuenta"],
    "French":     ["bonjour", "merci", "facture", "compte", "remboursement"],
    "German":     ["hallo", "bitte", "danke", "rechnung", "konto", "gesperrt"],
    "Portuguese": ["olá", "obrigado", "obrigada", "reembolso", "fatura"],
    "Italian":    ["ciao", "grazie", "fattura", "buongiorno", "addebito", "rimborso"],
}


def _normalise(text: str) -> str:
    return (text or "").lower()


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match whole words for single tokens and raw phrases for multi-word hints."""
    needle = phrase.lower().strip()
    if not needle:
        return False
    if " " in needle or "'" in needle:
        return needle in text
    return re.search(rf"\b{re.escape(needle)}\b", text) is not None


def _detect_language(text: str) -> str:
    lowered = _normalise(text)
    scores = {
        lang: sum(1 for hint in hints if _contains_phrase(lowered, hint))
        for lang, hints in _LANGUAGE_HINTS.items()
    }
    best_lang, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score <= 0:
        return "English"
    tied = [lang for lang, score in scores.items() if score == best_score]
    if len(tied) > 1:
        return "English"
    return best_lang


def _score_intent(text: str) -> tuple[str, float]:
    lowered = _normalise(text)
    best_intent, best_count = "General Support", 0
    total_keywords = 0
    for intent, keywords in _INTENT_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in lowered)
        total_keywords += count
        if count > best_count:
            best_count, best_intent = count, intent
    confidence = min(0.5 + best_count * 0.1, 0.97) if best_count else 0.45
    return best_intent, round(confidence, 2)


def _score_urgency(text: str) -> tuple[str, float, list[str]]:
    lowered = _normalise(text)
    for level in ["Critical", "High", "Medium", "Low"]:
        signals = [s for s in _URGENCY_SIGNALS[level] if s in lowered]
        if signals:
            base = {"Critical": 0.95, "High": 0.80, "Medium": 0.55, "Low": 0.30}[level]
            score = min(base + len(signals) * 0.02, 0.99)
            return level, round(score, 2), signals
    return "Medium", 0.50, []


# Mock tool implementations

def mock_classify_intent(ticket_text: str) -> ClassificationResult:
    """
    Mock classifier: keyword-based intent detection.
    REPLACE with: real_classify_intent() from tools.py
    (teammate: OCI Generative AI / custom classifier)
    """
    intent, confidence = _score_intent(ticket_text)
    language = _detect_language(ticket_text)

    # derive sub-intents from remaining keyword matches
    lowered = _normalise(ticket_text)
    sub_intents = [
        i for i, kws in _INTENT_KEYWORDS.items()
        if i != intent and any(kw in lowered for kw in kws)
    ]

    return ClassificationResult(
        intent=intent,
        language=language,
        confidence=confidence,
        sub_intents=sub_intents[:2],
    )


def mock_detect_urgency(ticket_text: str) -> UrgencyResult:
    """
    Mock urgency detector: keyword signal scoring.
    REPLACE with: real_detect_urgency() from tools.py
    (teammate: OCI Generative AI / urgency model)
    """
    urgency, priority_score, signals = _score_urgency(ticket_text)
    return UrgencyResult(
        urgency=urgency,
        priority_score=priority_score,
        urgency_signals=signals,
    )


def mock_retrieve_help_articles(ticket_text: str) -> RAGResult:
    """
    Mock RAG retrieval: returns canned articles relevant to detected topics.
    REPLACE with: real_retrieve_help_articles() from tools.py
    (teammate: RAG / vector search)
    """
    lowered = _normalise(ticket_text)

    article_library = [
        {
            "title": "Duplicate Payment Policy",
            "content": "If you have been charged more than once for the same transaction, "
                       "our billing team can issue a full refund within 3-5 business days.",
            "keywords": [
                "duplicate", "duplicate payment", "duplicate charge", "charged twice",
                "double charge", "double charged", "charged two times", "cobrado dos veces",
                "addebito doppio",
            ],
        },
        {
            "title": "Account Lockout Guide",
            "content": "Accounts are temporarily locked after 5 failed login attempts. "
                       "Use the 'Forgot Password' link or contact support to unlock.",
            "keywords": [
                "locked", "locked out", "lockout", "unlock", "failed login",
                "forgot password", "cannot log in", "can't log in", "account locked",
            ],
        },
        {
            "title": "How to Request a Refund",
            "content": "Refund requests can be submitted via the billing portal. "
                       "Processing takes 5-7 business days depending on your bank.",
            "keywords": ["refund", "reembolso", "rimborso", "money back", "remboursement"],
        },
        {
            "title": "Subscription Cancellation",
            "content": "You can cancel your subscription at any time from Account Settings. "
                       "Your access continues until the end of the current billing period.",
            "keywords": ["cancel", "cancellation", "unsubscribe", "cancel subscription"],
        },
        {
            "title": "Troubleshooting Login Issues",
            "content": "Common login issues include browser cache, expired sessions, and "
                       "2FA configuration. Clear your cache and try an incognito window.",
            "keywords": ["login", "log in", "sign in", "2fa", "password", "session"],
        },
        {
            "title": "Shipping & Delivery FAQs",
            "content": "Orders typically ship within 2 business days. Track your parcel "
                       "using the link in your confirmation email.",
            "keywords": ["shipping", "delivery", "package", "tracking", "order", "parcel"],
        },
        {
            "title": "Contacting Technical Support",
            "content": "For critical technical issues, our engineering team is available "
                       "24/7. Include error codes and screenshots in your ticket.",
            "keywords": ["error", "bug", "crash", "broken", "not working", "500", "timeout"],
        },
    ]

    scored = []
    for article in article_library:
        hits = sum(1 for keyword in article["keywords"] if _contains_phrase(lowered, keyword))
        if hits <= 0:
            continue
        score = min(0.62 + hits * 0.12, 0.99)
        scored.append(ArticleResult(
            title=article["title"],
            content=article["content"],
            score=round(score, 2),
        ))

    scored.sort(key=lambda a: a.score, reverse=True)
    return RAGResult(articles=scored[:3], query_used=ticket_text[:120])


def mock_route_to_department(intent: str, urgency: str) -> RoutingResult:
    """
    Mock router: maps intent + urgency to department and SLA.
    REPLACE with: real_route_to_department() from tools.py
    (teammate: routing / classifier)
    """
    routing_table: dict[str, dict] = {
        "Billing / Account Access": {
            "department": "Billing Support",
            "reason": "Ticket relates to payment, billing, or account access issues.",
        },
        "Technical Support": {
            "department": "Technical Support Team",
            "reason": "Ticket describes a technical error or system malfunction.",
        },
        "Shipping / Delivery": {
            "department": "Logistics & Fulfilment",
            "reason": "Ticket concerns a shipment, delivery, or order tracking query.",
        },
        "Product / Feature Request": {
            "department": "Product Team",
            "reason": "Ticket is a feature request or product improvement suggestion.",
        },
        "Account Management": {
            "department": "Account Services",
            "reason": "Ticket involves account settings, credentials, or profile changes.",
        },
        "General Support": {
            "department": "General Support Team",
            "reason": "Ticket does not match a specific department; routed to general queue.",
        },
    }

    sla_table: dict[str, str] = {
        "Critical": "Respond within 30 minutes",
        "High":     "Respond within 2 hours",
        "Medium":   "Respond within 8 hours",
        "Low":      "Respond within 24 hours",
    }

    entry   = routing_table.get(intent, routing_table["General Support"])
    sla     = sla_table.get(urgency, "Respond within 24 hours")
    conf    = 0.93 if intent in routing_table else 0.55

    return RoutingResult(
        department=entry["department"],
        sla=sla,
        routing_reason=entry["reason"],
        confidence=conf,
    )


def mock_generate_triage_report(
    ticket_text: str,
    intent: str,
    urgency: str,
    articles: list[ArticleResult],
    department: str,
    sla: str,
) -> ReportResult:
    """
    Mock report generator: rule-based summary and reply template.
    REPLACE with: real_generate_triage_report() from tools.py
    (teammate: OCI Generative AI LLM)
    """
    # Summary:
    article_titles = " and ".join(a.title for a in articles[:2]) if articles else "general topics"
    summary = (
        f"Customer submitted a '{intent}' ticket with {urgency} urgency. "
        f"Related help content found: {article_titles}. "
        f"Routed to {department} ({sla})."
    )

    # Suggested reply:
    urgency_opener = {
        "Critical": "We have immediately escalated your case.",
        "High":     "We have prioritised your case.",
        "Medium":   "We have logged your case and will look into it.",
        "Low":      "Thank you for getting in touch.",
    }.get(urgency, "Thank you for contacting us.")

    suggested_reply = (
        f"Thank you for reaching out. {urgency_opener} "
        f"Your ticket has been routed to our {department}. "
        f"You can expect a response per our SLA: {sla}. "
        "If you have any additional details, please reply to this message."
    )

    # Confidence: average of a realistic range
    confidence = round(0.80 + random.uniform(-0.05, 0.10), 2)

    return ReportResult(
        summary=summary,
        suggested_reply=suggested_reply,
        confidence=min(confidence, 0.99),
    )