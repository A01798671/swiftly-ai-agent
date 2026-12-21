"""
agent.py

Central orchestration layer for the Customer Support Triage Agent.

Entry point:
    run_triage(ticket_text: str) -> dict

Pipeline:
    ticket_text
      → classify_intent(ticket_text)
      → detect_urgency(ticket_text)
      → retrieve_help_articles(ticket_text)
      → route_to_department(intent, urgency)
      → generate_triage_report(ticket_text, intent, urgency, articles, dept, sla)
      → return final JSON dict

Tool selection (mock ↔ real) is controlled by feature flags in config.py.
Set USE_REAL_CLASSIFIER=true (etc.) to activate a teammate's implementation.
"""

import time
from app.config import (
    USE_REAL_CLASSIFIER,
    USE_REAL_URGENCY,
    USE_REAL_RAG,
    USE_REAL_ROUTER,
    USE_REAL_LLM_SUMMARY,
    DEFAULT_INTENT,
    DEFAULT_URGENCY,
    DEFAULT_DEPARTMENT,
    DEFAULT_SLA,
    DEFAULT_LANGUAGE,
    DEFAULT_PRIORITY,
    pipeline_mode,
)
from app.schemas import (
    ClassificationResult,
    UrgencyResult,
    RAGResult,
    RoutingResult,
    ReportResult,
    TriageOutput,
)
from app.utils import (
    safe_call,
    rule_based_summary,
    aggregate_confidence,
    get_logger,
    normalise_priority_score,
)

# Tool selection: mock vs real
# Teammates: when your implementation is ready, set the env flag to "true"
# and your function will be used automatically, no changes needed here.
from app.mock_tools import (
    mock_classify_intent,
    mock_detect_urgency,
    mock_retrieve_help_articles,
    mock_route_to_department,
    mock_generate_triage_report,
)

# Real tool imports (loaded only when activated via env flags)
if USE_REAL_CLASSIFIER:
    from app.tools import real_classify_intent as _classify_fn
else:
    _classify_fn = mock_classify_intent

if USE_REAL_URGENCY:
    from app.tools import real_detect_urgency as _urgency_fn
else:
    _urgency_fn = mock_detect_urgency

if USE_REAL_RAG:
    from app.tools import real_retrieve_help_articles as _rag_fn
else:
    _rag_fn = mock_retrieve_help_articles

if USE_REAL_ROUTER:
    from app.tools import real_route_to_department as _router_fn
else:
    _router_fn = mock_route_to_department

if USE_REAL_LLM_SUMMARY:
    from app.tools import real_generate_triage_report as _report_fn
else:
    _report_fn = mock_generate_triage_report


logger = get_logger("agent")


# Fallback objects: used when a tool call fails entirely

def _fallback_classification() -> ClassificationResult:
    return ClassificationResult(
        intent=DEFAULT_INTENT,
        language=DEFAULT_LANGUAGE,
        confidence=0.0,
        sub_intents=[],
    )

def _fallback_urgency() -> UrgencyResult:
    return UrgencyResult(
        urgency=DEFAULT_URGENCY,
        priority_score=DEFAULT_PRIORITY,
        urgency_signals=[],
    )

def _fallback_rag() -> RAGResult:
    return RAGResult(articles=[], query_used="")

def _fallback_routing(intent: str, urgency: str) -> RoutingResult:
    return RoutingResult(
        department=DEFAULT_DEPARTMENT,
        sla=DEFAULT_SLA,
        routing_reason="Fallback routing applied due to tool failure.",
        confidence=0.0,
    )


# Public entry point

def run_triage(ticket_text: str) -> dict:
    """
    Process a customer support ticket through the full triage pipeline.

    Args:
        ticket_text: Raw customer support message (any language, any length).

    Returns:
        A dict matching the TriageOutput schema — always valid JSON-serialisable,
        never raises an exception.

    This function is the integration point for the Streamlit dashboard:
        result = run_triage(ticket_text)
        # result is a plain dict — pass directly to st.json() or st.write()
    """
    pipeline_start = time.perf_counter()
    errors: list[str] = []

    logger.info("=" * 60)
    logger.info("▶  run_triage() START")
    logger.info("   ticket_chars=%d", len(ticket_text or ""))

    # Guard: empty / invalid input
    if not ticket_text or not ticket_text.strip():
        logger.warning("Empty ticket_text received — returning minimal fallback.")
        return TriageOutput(
            ticket_text=ticket_text or "",
            language=DEFAULT_LANGUAGE,
            intent=DEFAULT_INTENT,
            urgency=DEFAULT_URGENCY,
            priority_score=DEFAULT_PRIORITY,
            department=DEFAULT_DEPARTMENT,
            sla=DEFAULT_SLA,
            summary="No ticket content provided.",
            retrieved_articles=[],
            suggested_reply="Please provide your support request and we will be happy to help.",
            routing_reason="No content to classify.",
            confidence=0.0,
            status="error",
            errors=["ticket_text was empty"],
            mode=pipeline_mode(),
        ).to_dict()

    # STEP 1: Classify intent
    # Teammate (Classifier / OCI): replace mock via USE_REAL_CLASSIFIER=true
    logger.info("🔍 Step 1: classify_intent")
    classification: ClassificationResult = safe_call(
        _classify_fn,
        ticket_text,
        fallback=_fallback_classification(),
        tool_name="classify_intent",
        errors=errors,
    )

    intent    = classification.intent    or DEFAULT_INTENT
    language  = classification.language  or DEFAULT_LANGUAGE

    # STEP 2: Detect urgency
    # Teammate (Urgency / OCI): replace mock via USE_REAL_URGENCY=true
    logger.info("🚨 Step 2: detect_urgency")
    urgency_result: UrgencyResult = safe_call(
        _urgency_fn,
        ticket_text,
        fallback=_fallback_urgency(),
        tool_name="detect_urgency",
        errors=errors,
    )

    urgency        = urgency_result.urgency        or DEFAULT_URGENCY
    priority_score = normalise_priority_score(
        urgency_result.priority_score, default=DEFAULT_PRIORITY
    )

    # STEP 3: Retrieve relevant help articles (RAG)
    # Teammate (RAG): replace mock via USE_REAL_RAG=true
    logger.info("📚 Step 3: retrieve_help_articles")
    rag_result: RAGResult = safe_call(
        _rag_fn,
        ticket_text,
        fallback=_fallback_rag(),
        tool_name="retrieve_help_articles",
        errors=errors,
    )

    articles = rag_result.articles  # may be []

    # STEP 4: Route to department
    # Teammate (Router): replace mock via USE_REAL_ROUTER=true
    logger.info("🗂️  Step 4: route_to_department")
    routing: RoutingResult = safe_call(
        _router_fn,
        intent,
        urgency,
        fallback=_fallback_routing(intent, urgency),
        tool_name="route_to_department",
        errors=errors,
    )

    department     = routing.department     or DEFAULT_DEPARTMENT
    sla            = routing.sla            or DEFAULT_SLA
    routing_reason = routing.routing_reason or "Routing reason unavailable."

    # STEP 5: Generate summary and suggested reply
    # Teammate (OCI LLM): replace mock via USE_REAL_LLM_SUMMARY=true
    logger.info("✍️  Step 5: generate_triage_report")

    # Build a fallback using rule-based text in case the LLM step fails
    fb_summary, fb_reply = rule_based_summary(
        ticket_text, intent, urgency, department, sla
    )
    fallback_report = ReportResult(
        summary=fb_summary,
        suggested_reply=fb_reply,
        confidence=0.5,
    )

    report: ReportResult = safe_call(
        _report_fn,
        ticket_text,
        intent,
        urgency,
        articles,
        department,
        sla,
        fallback=fallback_report,
        tool_name="generate_triage_report",
        errors=errors,
    )

    summary         = report.summary         or fb_summary
    suggested_reply = report.suggested_reply or fb_reply

    # STEP 6: Aggregate pipeline confidence
    confidence = aggregate_confidence([
        classification.confidence,
        priority_score,
        routing.confidence,
        report.confidence,
    ])

    # Determine pipeline status
    if not errors:
        status = "success"
    elif len(errors) < 3:
        status = "partial"   # some tools failed but we have a usable result
    else:
        status = "error"

    elapsed = time.perf_counter() - pipeline_start
    logger.info("✅ run_triage() DONE in %.3fs | status=%s | errors=%d",
                elapsed, status, len(errors))
    logger.info("=" * 60)

    # Build and return final output
    output = TriageOutput(
        ticket_text=ticket_text,
        language=language,
        intent=intent,
        urgency=urgency,
        priority_score=priority_score,
        department=department,
        sla=sla,
        summary=summary,
        retrieved_articles=articles,
        suggested_reply=suggested_reply,
        routing_reason=routing_reason,
        confidence=confidence,
        status=status,
        errors=errors,
        mode=pipeline_mode(),
    )

    return output.to_dict()