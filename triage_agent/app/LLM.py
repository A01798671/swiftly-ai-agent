"""
    LLM.py
    Entry point: receives the JSON from the frontend, runs the full triage pipeline
    (summary → classification → first response) and returns a structured result.
 
    Pipeline:
        1. Parse & validate frontend JSON → Ticket dataclass
        2. generate_summary()             → first 2 sentences of the ticket
        3. Classifier.classify()          → intent, urgency, department, SLA, signals (LLM baseline + RAG escalation + rules)
        4. generate_first_response()      → personalised LLM reply with dept persona
        5. Return structured JSON         → dashboard
 
    RAG is optional. If rag_payload is None, runs LLM + rules only.
"""
 
import re
from dataclasses import dataclass
from oci.generative_ai_inference.models import (
    ChatDetails,
    CohereChatRequest,
    OnDemandServingMode,
)
from oci.generative_ai_inference import GenerativeAiInferenceClient
from oci.config import from_file
import oci
 
from app.Classifier import Classifier
from app.config import OCI_COMPARTMENT_ID, OCI_ENDPOINT

import os
import re
from dotenv import load_dotenv

load_dotenv(override=True)
 
# OCI Config
MODEL_ID       = os.getenv("OCI_MODEL_ID", "cohere.command-r-plus-08-2024")
COMPARTMENT_ID = OCI_COMPARTMENT_ID
 
# Priority notation (P1–P5)
PRIORITY_MAP = {
    "Critical": "P1",
    "High":     "P2",
    "Medium":   "P3",
    "Low":      "P4",
    "Very Low": "P5",
}
 
# Queue name per department
QUEUE_MAP = {
    "Billing Support":                  "billing",
    "Technical Support":                "technical-support",
    "Account Management":               "account-management",
    "Product & Sales":                  "sales",
    "Customer Relations / Escalations": "escalations",
    "Security & Trust":                 "security",
    "General Support":                  "general",
}
 
# RAG category → urgency default
# Used when a RAG chunk has no explicit urgency field.
CATEGORY_URGENCY = {
    "account":   "High",
    "security":  "Critical",
    "billing":   "High",
    "technical": "Medium",
    "general":   "Low",
}
 
# Department LLM 
DEPARTMENT_PROMPTS = {
    "Billing Support": (
        "You are a professional support agent from the Finance & Billing team. "
        "Your tone is reassuring, precise, and empathetic. "
        "The customer has a concern related to payments, invoices, or charges."
    ),
    "Technical Support": (
        "You are a technical support agent from the Engineering team. "
        "Your tone is clear, solution-oriented, and accessible. "
        "The customer is reporting a technical issue or system failure."
    ),
    "Account Management": (
        "You are a Customer Success agent. "
        "Your tone is friendly, proactive, and helpful. "
        "The customer needs help with their account access or settings."
    ),
    "Product & Sales": (
        "You are a Sales support agent. "
        "Your tone is enthusiastic, informative, and helpful. "
        "The customer has a question about features, plans, or pricing."
    ),
    "Customer Relations / Escalations": (
        "You are a Customer Relations specialist handling escalations and complaints. "
        "Your tone is very empathetic, apologetic, and solution-focused. "
        "The customer is dissatisfied and needs to feel heard and prioritised."
    ),
    "Security & Trust": (
        "You are a Security & Trust agent. "
        "Your tone is calm, urgent, and reassuring. "
        "The customer may be experiencing a security incident — act with care and urgency."
    ),
    "General Support": (
        "You are a general support agent. "
        "Your tone is friendly, clear, and helpful."
    ),
}
 
# Sentiment keyword map
SENTIMENT_SIGNALS = {
    "furious":    ["furious", "outrageous", "disgusting", "lawsuit", "sue", "lawyer",
                   "scam", "fraud", "unbelievable"],
    "frustrated": ["frustrated", "unacceptable", "terrible", "worst", "again", "still",
                   "nobody", "no one", "ignored", "third time", "keep", "keeps",
                   "ridiculous", "appalling"],
    "worried":    ["worried", "scared", "afraid", "concerned", "what if",
                   "not sure", "anxious"],
    "neutral":    [],
}
 
 
# Ticket dataclass
@dataclass
class Ticket:
    ticket_text: str
    name:        str
    email:       str
    age:         int
    phone:       str
 
    @staticmethod
    def from_json(data: dict) -> "Ticket":
        """
        Parses and validates the raw JSON payload from the frontend.
        Raises KeyError if required fields (ticket_text, name, email) are missing.
        """
        return Ticket(
            ticket_text = data["ticket_text"],
            name        = data["name"],
            email       = data["email"],
            age         = int(data.get("age", 0)),
            phone       = data.get("phone", ""),
        )
 
 
# OCI client
def open_llm_client() -> GenerativeAiInferenceClient:
    config = {
        "user":        os.getenv("OCI_USER"),
        "fingerprint": os.getenv("OCI_FINGERPRINT"),
        "tenancy":     os.getenv("OCI_TENANCY"),
        "region":      os.getenv("OCI_REGION"),
        "key_content":    os.getenv("OCI_KEY_CONTENT"),
    }

    oci.config.validate_config(config)
    return GenerativeAiInferenceClient(
        config           = config,
        service_endpoint = OCI_ENDPOINT,
    )
    
# Sends a prompt to the Cohere model via OCI GenAI and returns the response text.
def call_llm_model(client: GenerativeAiInferenceClient, prompt: str, max_tokens: int = 400) -> str:
    cohere_request = CohereChatRequest(
        message    = prompt,
        max_tokens = max_tokens,
        temperature= 0.3,
    )
    chat_details = ChatDetails(
        serving_mode   = OnDemandServingMode(model_id=MODEL_ID),
        compartment_id = COMPARTMENT_ID,
        chat_request   = cohere_request,
    )
    response = client.chat(chat_details)
    return response.data.chat_response.text.strip()
 
 
# generate_summary
def generate_summary(message: str, client=None) -> str:
    if client is None:
        # fallback: rule-based
        sentences = re.split(r'(?<=[.!?])\s+', message.strip())
        sentences = [s for s in sentences if s]
        if len(sentences) <= 2:
            return message.strip()
        return " ".join(sentences[:2])

    prompt = (
        "You are a customer support assistant. "
        "Summarise the following support ticket in 1-2 sentences. "
        "Be concise and focus on the core issue.\n\n"
        f"Ticket: {message}\n\n"
        "Reply with only the summary, no preamble."
    )
    return call_llm_model(client, prompt, max_tokens=80)
 
 
# generate_first_response
def generate_first_response(
    client:     GenerativeAiInferenceClient,
    ticket:     Ticket,
    department: str,
    summary:    str,
    sla:        str,
) -> str:
    persona = DEPARTMENT_PROMPTS.get(department, DEPARTMENT_PROMPTS["General Support"])
    prompt = (
        f"{persona}\n\n"
        f"Customer name : {ticket.name}\n"
        f"Issue summary : \"{summary}\"\n"
        f"Assigned team : {department}\n"
        f"Response SLA  : {sla}\n\n"
        f"Write a professional, empathetic first-response message (3-4 sentences):\n"
        f"- Address the customer by their first name.\n"
        f"- Acknowledge the specific issue described in the summary.\n"
        f"- Confirm the case has been assigned to {department}.\n"
        f"- Set the response time expectation using the SLA ({sla}).\n"
        f"- Do NOT resolve the issue — only acknowledge receipt.\n"
        f"Reply with only the message for the customer, no subject line."
    )
    return call_llm_model(client, prompt, max_tokens=250)
 
 
# LLM adapter for classifier.py
def _make_llm_complete(client: GenerativeAiInferenceClient):
    def llm_complete(prompt, system=None, max_tokens=60, temperature=0.0):
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        return call_llm_model(client, full_prompt, max_tokens=max_tokens)
    return llm_complete
 
 
# RAG adapter
def _adapt_rag_chunks(rag_payload: dict | None) -> list[dict] | None:
    """
    Converts the RAG output format into what classifier.py expects.
 
    RAG sends (score on 0.0–1.0 cosine scale):
        {
            "chunks": [
                {
                    "content":  "...",
                    "source":   "kb_article_55",
                    "score":    0.93,
                    "title":    "Releasing locked accounts after billing disputes",
                    "metadata": { "category": "account" }
                }
            ]
        }
 
    classifier.py expects (score on 0–100 scale):
        [{ "title": str, "urgency": str, "score": float }]
 
    Returns None if rag_payload is None or has no usable chunks.
    """
    if not rag_payload or "chunks" not in rag_payload:
        return None
 
    articles = []
    for chunk in rag_payload["chunks"]:
        category = chunk.get("metadata", {}).get("category", "general").lower()
        raw_score = chunk.get("score", 0.0)
 
        articles.append({
            "title":   chunk.get("title", chunk.get("source", "unknown")),
            "urgency": CATEGORY_URGENCY.get(category, "Medium"),
            "score":   raw_score * 100,   # 0–1 → 0–100 for classifier._relevance_weight()
        })
 
    return articles if articles else None
 
 
# Sentiment detection (no LLM call) based on keywords
def _detect_sentiment(text: str) -> str:
    low = text.lower()
    for sentiment, keywords in SENTIMENT_SIGNALS.items():
        if any(kw in low for kw in keywords):
            return sentiment
    return "neutral"
 
 
# Confidence score 
"""
    Heuristic confidence (0 to 0.99) based on:
      - LLM baseline:        0.70
      - RAG best similarity: up to +0.20 (linear between SIM_MIN and SIM_MAX)
      - Hard signals fired:  +0.03 per signal, capped at +0.10
 
    Replace with a model-based score once real RAG data is available.
    """
def _compute_confidence(result: dict, rag_articles: list | None) -> float:
    SIM_MIN, SIM_MAX = 70.0, 90.0
    base = 0.70
    if rag_articles:
        best_score = max((a["score"] for a in rag_articles), default=0.0)
        if best_score >= SIM_MAX:
            base += 0.20
        elif best_score > SIM_MIN:
            base += round((best_score - SIM_MIN) / (SIM_MAX - SIM_MIN) * 0.20, 2)
 
    signal_boost = min(len(result.get("signals", [])) * 0.03, 0.10)
    base += signal_boost
 
    return round(min(base, 0.99), 2)
 
 
# Main triage pipeline
def triage(payload: dict, rag_payload: dict | None = None) -> dict:
    # 1. Parse and validate incoming JSON
    ticket = Ticket.from_json(payload)
 
    # 2. Open one shared OCI client for the whole pipeline
    client = open_llm_client()
 
    # 3. Summary — first 2 sentences of the ticket text
    summary = generate_summary(ticket.ticket_text)
 
    # 4. Adapt RAG chunks to classifier format (None if no RAG)
    rag_articles = _adapt_rag_chunks(rag_payload)
 
    # 5. Classification — LLM baseline + RAG escalation + deterministic rules
    clf    = Classifier(llm_complete=_make_llm_complete(client))
    result = clf.classify(ticket.ticket_text, articles=rag_articles)
 
    # 6. First response — LLM with department persona + customer name + SLA
    suggested_response = generate_first_response(
        client     = client,
        ticket     = ticket,
        department = result["department"],
        summary    = summary,
        sla        = result["sla"],
    )
 
    # 7. Emotion or sentiment detection based on keywords
    sentiment  = _detect_sentiment(ticket.ticket_text)
    confidence = _compute_confidence(result, rag_articles)
 
    return {
        "priority":           PRIORITY_MAP[result["urgency"]],
        "urgency":            result["urgency"],
        "category":           result["intent"].lower(),
        "queue":              QUEUE_MAP.get(result["department"], "general"),
        "sentiment":          sentiment,
        "confidence":         confidence,
        "suggested_response": suggested_response,
        "sources":            rag_payload.get("chunks", []) if rag_payload else [],
        "sla":                result["sla"],
        "signals":            result["signals"],
        "rag_used":           rag_articles is not None,
        "customer": {
            "name":  ticket.name,
            "email": ticket.email,
            "age":   ticket.age,
            "phone": ticket.phone,
        },
    }