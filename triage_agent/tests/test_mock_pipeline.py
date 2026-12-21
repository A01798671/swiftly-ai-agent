"""Regression tests for the local mock triage pipeline."""

from app.agent import run_triage
from app.config import pipeline_mode
from app.mock_tools import mock_classify_intent, mock_retrieve_help_articles
from app.utils import normalise_priority_score
from api import app
from fastapi.testclient import TestClient


client = TestClient(app)


def test_english_ticket_with_account_is_not_italian():
    result = mock_classify_intent(
        "I cannot access my account after the latest update."
    )
    assert result.language == "English"


def test_italian_ticket_is_still_detected():
    result = mock_classify_intent("Ciao, grazie. Ho un problema con la fattura.")
    assert result.language == "Italian"


def test_spanish_ticket_is_still_detected():
    result = mock_classify_intent(
        "Hola, me han cobrado dos veces. Por favor necesito un reembolso."
    )
    assert result.language == "Spanish"


def test_duplicate_payment_does_not_retrieve_lockout_article():
    rag = mock_retrieve_help_articles(
        "There is a duplicate payment on my account. Please refund it."
    )
    titles = [article.title for article in rag.articles]
    assert "Duplicate Payment Policy" in titles
    assert "Account Lockout Guide" not in titles


def test_lockout_ticket_still_retrieves_lockout_article():
    rag = mock_retrieve_help_articles(
        "My account is locked after too many failed login attempts."
    )
    titles = [article.title for article in rag.articles]
    assert "Account Lockout Guide" in titles


def test_priority_score_is_normalised_between_zero_and_one():
    result = run_triage(
        "I was charged twice for the same payment. Please refund the duplicate charge."
    )
    assert 0.0 <= result["priority_score"] <= 1.0
    assert result["language"] == "English"
    assert result["mode"] == "mock"


def test_priority_normaliser_accepts_zero_to_one_and_zero_to_ten():
    assert normalise_priority_score(0.84) == 0.84
    assert normalise_priority_score(8.4) == 0.84
    assert normalise_priority_score(None) == 0.5


def test_health_and_triage_report_mock_mode():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["mode"] == "mock"
    assert pipeline_mode() == "mock"

    response = client.post(
        "/triage",
        json={
            "ticket_text": "Please help with my account settings.",
            "name": "Alex",
            "email": "alex@example.com",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "mock"
    assert payload["language"] == "English"
