"""
api.py
------
FastAPI wrapper around run_triage().
React frontend calls POST /triage with the ticket data.

Run:
    uvicorn api:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from app.agent import run_triage
from app.config import CORS_ORIGINS, pipeline_mode

app = FastAPI(title="TriageAI API", version="1.0.0")

# Allow the local React / Streamlit apps to call this API.
# Override CORS_ORIGINS when the UI is served from another host.
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TicketRequest(BaseModel):
    ticket_text: str
    name:  Optional[str] = ""
    email: Optional[str] = ""
    age:   Optional[int] = None
    phone: Optional[str] = ""

class HealthResponse(BaseModel):
    status: str
    version: str
    mode: str

@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "version": "1.0.0", "mode": pipeline_mode()}

@app.post("/triage")
def triage(req: TicketRequest):
    result = run_triage(req.ticket_text)
    # attach customer info
    result["customer"] = {
        "name":  req.name,
        "email": req.email,
        "age":   req.age,
        "phone": req.phone or "—",
    }
    return result