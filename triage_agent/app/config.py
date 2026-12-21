"""
config.py

Central configuration for the triage agent.
All environment variables and feature flags live here.

OCI teammates: set your OCI Generative AI credentials via env vars or .env file.
RAG teammates: set your vector DB endpoint / collection name here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(override=True)

# Feature flags: flip these to True as teammates connect real tools
USE_REAL_CLASSIFIER   = os.getenv("USE_REAL_CLASSIFIER",   "false").lower() == "true"
USE_REAL_URGENCY      = os.getenv("USE_REAL_URGENCY",      "false").lower() == "true"
USE_REAL_RAG          = os.getenv("USE_REAL_RAG",          "false").lower() == "true"
USE_REAL_ROUTER       = os.getenv("USE_REAL_ROUTER",       "false").lower() == "true"
USE_REAL_LLM_SUMMARY  = os.getenv("USE_REAL_LLM_SUMMARY",  "false").lower() == "true"

# OCI Generative AI  (teammate: OCI integration)
OCI_COMPARTMENT_ID    = os.getenv("OCI_COMPARTMENT_ID", "")
OCI_MODEL_ID          = os.getenv("OCI_MODEL_ID", "cohere.command-r-plus")
OCI_ENDPOINT          = os.getenv("OCI_ENDPOINT", "")
OCI_CONFIG_PROFILE    = os.getenv("OCI_CONFIG_PROFILE", "DEFAULT")  # ~/.oci/config profile

# RAG / Vector Search  (teammate: RAG integration)
RAG_ENDPOINT          = os.getenv("RAG_ENDPOINT", "http://localhost:8001")
RAG_TOP_K             = int(os.getenv("RAG_TOP_K", "3"))
RAG_MIN_SCORE         = float(os.getenv("RAG_MIN_SCORE", "0.4"))

# Classification / Routing
CLASSIFIER_ENDPOINT   = os.getenv("CLASSIFIER_ENDPOINT", "http://localhost:8002")

# Browser origins allowed to call the FastAPI backend
CORS_ORIGINS          = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:8501,http://localhost:3001",
    ).split(",")
    if origin.strip()
]

# Pipeline defaults / fallbacks
DEFAULT_INTENT        = "General Support"
DEFAULT_URGENCY       = "Medium"
DEFAULT_DEPARTMENT    = "General Support Team"
DEFAULT_SLA           = "Respond within 24 hours"
DEFAULT_LANGUAGE      = "English"
DEFAULT_PRIORITY      = 0.5
PIPELINE_TIMEOUT_SECS = int(os.getenv("PIPELINE_TIMEOUT_SECS", "30"))


def pipeline_mode() -> str:
    """Return mock, hybrid, or live depending on the real-tool feature flags."""
    flags = (
        USE_REAL_CLASSIFIER,
        USE_REAL_URGENCY,
        USE_REAL_RAG,
        USE_REAL_ROUTER,
        USE_REAL_LLM_SUMMARY,
    )
    if all(flags):
        return "live"
    if any(flags):
        return "hybrid"
    return "mock"