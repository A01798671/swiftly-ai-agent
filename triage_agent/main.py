"""
main.py
Standalone entry point and test harness for the triage pipeline.

Run locally:
    python main.py

Or call run_triage() directly from Streamlit:
    from app import run_triage
    result = run_triage(ticket_text)
"""

import json
from app.agent import run_triage

# Test tickets — covers multiple intents, urgencies, and languages

TEST_TICKETS = [
    # 1 — High urgency billing issue (primary demo ticket)
    "I was charged twice and now my account is locked. I need this fixed urgently.",

    # 2 — Technical issue with medium urgency
    "The app keeps crashing whenever I try to upload a file. This has been happening "
    "for two days now. Please help.",

    # 3 — Shipping / delivery query
    "My order #98123 was supposed to arrive last Tuesday but I haven't received it. "
    "Can you check the tracking?",

    # 4 — Critical account access issue
    "URGENT: I cannot log into my account at all and I have an important meeting "
    "in one hour that requires system access. Emergency please!",

    # 5 — Spanish-language ticket
    "Hola, me han cobrado dos veces en mi tarjeta este mes. Por favor necesito un "
    "reembolso lo antes posible.",

    # 6 — Low urgency feature request
    "It would be great if you could add dark mode to the mobile app. "
    "Just a suggestion when you have time.",
]


def _print_result(result: dict, label: str = "") -> None:
    """Pretty-print a triage result to console."""
    divider = "─" * 60
    print(f"\n{divider}")
    if label:
        print(f"  {label}")
    print(divider)
    print(f"  Ticket    : {result['ticket_text'][:70]}...")
    print(f"  Language  : {result['language']}")
    print(f"  Intent    : {result['intent']}")
    print(f"  Urgency   : {result['urgency']}  (priority: {result['priority_score']})")
    print(f"  Department: {result['department']}")
    print(f"  SLA       : {result['sla']}")
    print(f"  Summary   : {result['summary']}")
    print(f"  Reply     : {result['suggested_reply']}")
    print(f"  Articles  : {[a['title'] for a in result['retrieved_articles']]}")
    print(f"  Confidence: {result['confidence']}")
    print(f"  Status    : {result['status']}")
    if result["errors"]:
        print(f"  ⚠ Errors  : {result['errors']}")
    print(divider)


def main():
    print("\n" + "═" * 60)
    print("  CUSTOMER SUPPORT TRIAGE AGENT — Test Run")
    print("═" * 60)

    # Primary demo ticket:
    print("\n🎯 PRIMARY DEMO TICKET")
    result = run_triage(TEST_TICKETS[0])
    _print_result(result, "Primary Demo Ticket")

    # Full JSON output (what Streamlit dashboard receives)
    print("\n📦 Full JSON output (Streamlit payload):")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    # All test tickets:
    print("\n\n🧪 ALL TEST TICKETS")
    for i, ticket in enumerate(TEST_TICKETS[1:], start=2):
        r = run_triage(ticket)
        _print_result(r, f"Test Ticket #{i}")

    # Edge case: empty ticket:
    print("\n⚠️  EDGE CASE: empty ticket")
    empty_result = run_triage("")
    _print_result(empty_result, "Empty ticket")

    print("\n✅ All tests complete.\n")


if __name__ == "__main__":
    main()