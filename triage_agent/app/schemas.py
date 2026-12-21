"""
schemas.py
----------
All input / output contracts for the triage pipeline.

Every tool must accept and return these dataclasses / TypedDicts so that:
  - Mock tools and real tools are drop-in replacements.
  - The Streamlit dashboard gets a guaranteed JSON shape.
  - Teammates know exactly what their function must produce.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


# Shared primitives

@dataclass
class ArticleResult:
    """A single retrieved help article from the RAG / vector store."""
    title: str
    content: str          # short preview / snippet
    score: float          # similarity score 0-1
    urgency: str = "Medium"


# Tool output schemas: each teammate's tool must return one of these objects

@dataclass
class ClassificationResult:
    """
    Output of classify_intent().
    Teammate (Classifier): return this object from your function.
    """
    intent: str                  # e.g. "Billing / Account Access"
    language: str                # detected language, e.g. "English"
    confidence: float            # 0-1
    sub_intents: List[str] = field(default_factory=list)   # optional extras


@dataclass
class UrgencyResult:
    """
    Output of detect_urgency().
    Teammate (Urgency / OCI): return this object from your function.
    """
    urgency: str          # "Low" | "Medium" | "High" | "Critical"
    priority_score: float # 0-1
    urgency_signals: List[str] = field(default_factory=list)  # keywords that drove score


@dataclass
class RAGResult:
    """
    Output of retrieve_help_articles().
    Teammate (RAG): return this object from your function.
    """
    articles: List[ArticleResult] = field(default_factory=list)
    query_used: str = ""


@dataclass
class RoutingResult:
    """
    Output of route_to_department().
    Teammate (Router): return this object from your function.
    """
    department: str       # e.g. "Billing Support"
    sla: str              # e.g. "Respond within 2 hours"
    routing_reason: str   # human-readable explanation
    confidence: float     # 0-1


@dataclass
class ReportResult:
    """
    Output of generate_triage_report().
    Teammate (OCI LLM / Summary): return this object from your function.
    """
    summary: str
    suggested_reply: str
    confidence: float


# Final pipeline output: this is what run_triage() returns as a dict

@dataclass
class TriageOutput:
    """
    The canonical output shape for the Streamlit dashboard.
    run_triage() converts this to a plain dict via .to_dict().
    """
    ticket_text: str
    language: str
    intent: str
    urgency: str
    priority_score: float
    department: str
    sla: str
    summary: str
    retrieved_articles: List[ArticleResult]
    suggested_reply: str
    routing_reason: str
    confidence: float
    status: str           # "success" | "partial" | "error"
    errors: List[str]
    signals: List[str] = field(default_factory=list)
    mode: str = "mock"    # "mock" | "hybrid" | "live"

    def to_dict(self) -> dict:
        """Serialize to a plain dict suitable for JSON / Streamlit."""
        return {
            "ticket_text":        self.ticket_text,
            "language":           self.language,
            "intent":             self.intent,
            "urgency":            self.urgency,
            "priority_score":     round(self.priority_score, 4),
            "department":         self.department,
            "sla":                self.sla,
            "summary":            self.summary,
            "retrieved_articles": [
                {
                    "title":   a.title,
                    "content": a.content,
                    "score":   round(a.score, 4),
                }
                for a in self.retrieved_articles
            ],
            "suggested_reply":    self.suggested_reply,
            "routing_reason":     self.routing_reason,
            "confidence":         round(self.confidence, 4),
            "status":             self.status,
            "errors":             self.errors,
            "mode":               self.mode,
        }