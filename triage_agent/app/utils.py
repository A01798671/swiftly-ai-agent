"""
utils.py
Shared utility helpers for the triage pipeline.

Key helpers:
  - safe_call()  — wraps any tool call with error handling + fallback
  - get_logger() — consistent logging across all modules
  - rule_based_summary() — last-resort text summary when LLM is unavailable
"""
from __future__ import annotations

import logging
import time
import traceback
from typing import Callable, TypeVar, Any

T = TypeVar("T")


# Logging

def get_logger(name: str = "triage") -> logging.Logger:
    """Return a consistently formatted logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                datefmt="%H:%M:%S",
            )
        )
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    return logger


logger = get_logger("utils")


# Safe tool caller

def safe_call(
    fn: Callable[..., T],
    *args,
    fallback: T,
    tool_name: str = "",
    errors: list[str] | None = None,
    **kwargs,
) -> T:
    """
    Call fn(*args, **kwargs).  On any exception:
      - Log the error with full traceback.
      - Append a human-readable message to `errors` list (if provided).
      - Return `fallback` instead of crashing.

    Usage:
        result = safe_call(
            classify_intent,
            ticket_text,
            fallback=ClassificationResult(intent="General Support", ...),
            tool_name="classify_intent",
            errors=error_list,
        )
    """
    label = tool_name or getattr(fn, "__name__", "unknown_tool")
    t0 = time.perf_counter()
    try:
        result = fn(*args, **kwargs)
        elapsed = time.perf_counter() - t0
        logger.debug("✅ %s completed in %.3fs", label, elapsed)
        return result
    except Exception as exc:
        elapsed = time.perf_counter() - t0
        tb = traceback.format_exc()
        logger.error("❌ %s failed after %.3fs: %s\n%s", label, elapsed, exc, tb)
        msg = f"{label} failed: {type(exc).__name__}: {exc}"
        if errors is not None:
            errors.append(msg)
        return fallback


# Rule-based fallback summary (when LLM is unavailable)

def rule_based_summary(
    ticket_text: str,
    intent: str,
    urgency: str,
    department: str,
    sla: str,
) -> tuple[str, str]:
    """
    Generate a minimal but coherent summary and suggested reply
    without any LLM call.  Used as the last-resort fallback.

    Returns:
        (summary, suggested_reply)
    """
    # Truncate ticket for summary
    snippet = ticket_text[:120].rstrip()
    if len(ticket_text) > 120:
        snippet += "..."

    summary = (
        f"Ticket classified as '{intent}' with {urgency} urgency. "
        f"Routed to {department}. Original message: \"{snippet}\""
    )

    urgency_phrases = {
        "Critical": "We have immediately escalated your request to our on-call team.",
        "High":     "We have prioritised your request for urgent handling.",
        "Medium":   "We have logged your request and will address it shortly.",
        "Low":      "Thank you for your message.",
    }
    opener = urgency_phrases.get(urgency, "Thank you for contacting us.")

    suggested_reply = (
        f"{opener} Your case has been routed to {department}. "
        f"Expected response time: {sla}. "
        "Please do not hesitate to reply if you have additional information."
    )

    return summary, suggested_reply


# Confidence aggregator

def normalise_priority_score(score: float | int | None, default: float = 0.5) -> float:
    """
    Canonical priority scale is 0.0–1.0.
    Values greater than 1 are treated as a 0–10 score and converted.
    """
    try:
        value = float(score)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    if value > 1.0:
        value = value / 10.0
    return round(max(0.0, min(1.0, value)), 4)


def aggregate_confidence(scores: list[float]) -> float:
    """
    Combine multiple confidence scores into a single pipeline confidence.
    Uses a weighted harmonic mean — penalises any single low score.
    """
    valid = [s for s in scores if 0 < s <= 1]
    if not valid:
        return 0.5
    harmonic = len(valid) / sum(1 / s for s in valid)
    return round(harmonic, 4)