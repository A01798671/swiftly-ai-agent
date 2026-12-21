import json
import re
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("classifier")

INTENTS = ["Billing", "Technical", "Account", "Product", "Complaint",
           "Security", "General"]

URGENCY_LEVELS = ["Very Low", "Low", "Medium", "High", "Critical"]
URGENCY_RANK = {lvl: i for i, lvl in enumerate(URGENCY_LEVELS)}

DEPARTMENT_MAP = {
    "Billing":   "Billing Support",
    "Technical": "Technical Support",
    "Account":   "Account Management",
    "Product":   "Product & Sales",
    "Complaint": "Customer Relations / Escalations",
    "Security":  "Security & Trust",
    "General":   "General Support Team",
}

# Time urgency
SLA_MAP = {
    "Critical": "1 hour",
    "High":     "4 hours",
    "Medium":   "1 business day",
    "Low":      "2 business days",
    "Very Low": "3 business days",
}

#RAG confidence interval
SIM_MIN = 70.0
SIM_MAX = 90.0

#Keywords for urgency
URGENCY_SIGNALS = {
    "Critical": [
        # Security & access
        "breach", "hacked", "hack", "data leak", "unauthorized",
        "fraud", "compromised", "stolen card", "account takeover",
        "phishing", "ransomware", "malware", "identity theft",
        "stolen credentials", "unauthorized access", "suspicious login",
        "account stolen", "someone logged in", "unknown login",
        # Full outage
        "outage", "system down", "complete outage", "total outage",
        "service down", "platform down", "all users affected",
        "nothing is working", "everything is down", "site is down",
        "app is down", "completely broken", "fully down",
        # Immediate financial harm
        "large unauthorized charge", "thousands charged",
        "all my money", "wiped my account", "bank account emptied",
        "credit card stolen", "card cloned", "multiple unauthorized",
        "recurring unauthorized", "charged every day",
        # Data loss
        "lost all data", "data deleted", "all files gone",
        "database corrupted", "data wiped", "permanent data loss",
        # Legal / regulatory
        "gdpr", "data protection violation", "regulatory breach",
        "legal action", "lawsuit filed", "reporting to authorities",
        # Life impact
        "cannot work", "business stopped", "production down",
        "revenue loss", "losing customers", "emergency",
        "critical issue", "life critical", "medical",
    ],
    "High": [
        "outage", "is down", "can't log in", "cannot log in", "locked out",
        "charged twice", "double charge", "double charged", "failed payment",
        "payment failed", "not working", "urgent", "asap", "immediately",
        "refund", "service down", "can't access", "cannot access",
        "blocked", "can't use", "cannot use", "stopped working",
        "broken", "keeps failing", "repeatedly failing",
        "incorrect charge", "wrong charge", "overcharged",
        "need this fixed", "fix this now", "resolve immediately","urgent",
    ],
}

# Security department override
SECURITY_OVERRIDE = [
    "breach", "hacked", "unauthorized", "phishing", "compromised",
    "suspicious login", "data leak", "account takeover", "fraud",
]

#Add one point for negative sentiments
NEGATIVE_SENTIMENT = [
    "furious", "unacceptable", "disgusted", "terrible", "worst", "scam",
    "lawyer", "sue", "ridiculous", "angry", "appalling", "cancel my",
]

# Lightweight keyword sets for the no-LLM rule-based fallback classifier
INTENT_KEYWORDS = {
    "Billing":   ["charge", "charged", "payment", "invoice", "refund",
                  "billing", "subscription", "price", "overcharged"],
    "Technical": ["bug", "error", "crash", "not working", "broken", "outage",
                  "down", "loading", "glitch", "500 error", "timeout"],
    "Account":   ["login", "log in", "locked", "password",
                  "reset", "username", "sign in", "2fa", "verification",
                  "my account", "account locked", "can't access account",
                  "account setting", "account settings", "profile",     
                  "change my account", "update my account", "lock", "unlock",           
                  "preferences", "notification settings", "privacy settings"], 
    "Product":   ["feature", "how do i", "does it", "plan", "upgrade",
                  "enquiry", "question about", "can i", "supported",
                  "delivery", "shipping", "address", "change address",
                  "delivery address", "order address", "where is my order", 
                  "never received", "not received", "never arrived",
                  "order never", "didn't receive", "not delivered"],
    "Complaint": ["complaint", "poor service", "rude", "waiting", "ignored", "dissatisfied",
                  "unacceptable", "ridiculous", "speak to a manager",
                  "supervisor", "third time", "no one helps", "no one will", "not been resolved",
                  "again", "still not", "still haven't", "still waiting", "already contacted",
                  "as i said before", "weeks now", "unresolved in days"],
    "Security":  ["hacked", "breach", "phishing", "suspicious", "fraud",
                  "unauthorized", "compromised"],
    "General":   [],
}

#Financial impact words
FINANCIAL_KEYWORDS = [
    "overcharged", "charged twice", "double charge", "double charged",
    "double bill", "billed twice", "unauthorized charge", "wrong amount",
    "extra charge", "money was taken", "deducted", "debited",
    "didn't receive refund", "lost money", "incorrectly charged",
]

#Amount of money deemed to be large and modifiable
LARGE_AMOUNT = 500.0

_AMOUNT_SYMBOL = re.compile(r"[$£€]\s?([\d,]+(?:\.\d+)?)")
_AMOUNT_WORDS = re.compile(
    r"([\d,]+(?:\.\d+)?)\s?(?:dollars|pounds|euros|usd|gbp|eur)", re.I
)


LOW_PRIORITY_SIGNALS = [
    "no rush", "no hurry", "not urgent", "whenever you get a chance",
    "whenever you can", "just a suggestion", "feature request",
    "feature suggestion", "just feedback", "fyi", "low priority",
]

#A complaint is an ESCALATION only if other teams already failed to resolve it.
#These are the single-message proxies for "this has been unresolved elsewhere".
ESCALATION_SIGNALS = [
    "third time", "fourth time", "again", "still not", "still haven't",
    "still waiting", "no one has", "no one helps", "no one will",
    "already contacted", "as i said before", "weeks now",
    "speak to a manager", "supervisor", "escalate", "not been resolved",
    "unresolved", "cancel my", "sue", "lawyer", "unacceptable", "ridiculous",
]

# Escalation Critical
ESCALATION_SIGNALS_CRITICAL = [
    "third time", "fourth time", "already contacted", "as i said before",
    "weeks now", "speak to a manager", "supervisor", "escalate",
    "not been resolved", "unresolved", "sue", "lawyer", "lawsuit",
    "no one has", "no one helps", "no one will",
]

# Escalation High (but not Critical)
ESCALATION_SIGNALS_HIGH = [
    "still not", "still haven't", "still waiting",
    "unacceptable", "ridiculous", "cancel my",
]


class Classifier:
    def __init__(self, llm_complete=None):

        self._llm = llm_complete


    def classify(self, ticket_text, articles=None):

        text = (ticket_text or "").strip()
        low = text.lower()

        #baseline
        base = self._llm_classify(text) if self._llm else None
        if not base:
            base = self._rule_classify(low)
        intent = base["intent"]
        urgency = base["urgency"]

        signals = []

        #escalation
        floor = self._urgency_floor(low, signals)
        if floor and URGENCY_RANK[floor] > URGENCY_RANK[urgency]:
            urgency = floor

        #rag escalation
        urgency = self._apply_rag(urgency, articles, signals)

        #financial escalation
        urgency = self._apply_financial_impact(urgency, low, signals)

        #multiple issue
        urgency = self._apply_multi_issue(urgency, low, signals)

        
        if any(kw in low for kw in NEGATIVE_SENTIMENT):
            signals.append("negative_sentiment -> floor High")
            urgency = self._raise_to(urgency, "High")

        #security override
        if any(kw in low for kw in SECURITY_OVERRIDE):
            signals.append("security_override")
            intent = "Security"
            if URGENCY_RANK[urgency] < URGENCY_RANK["High"]:
                urgency = "High"

        #safety net
        if intent not in INTENTS:
            intent = "General"
        if urgency not in URGENCY_LEVELS:
            urgency = "Medium"
        return {
            "intent":     intent,
            "urgency":    urgency,
            "department": self._route(intent, low, signals),
            "sla":        SLA_MAP[urgency],
            "signals":    signals,
        }

    #LLM classifier
    def _llm_classify(self, text):
        system = (
            "You are a customer-support triage classifier. Read the ticket and "
            "reply with ONLY a compact JSON object, no markdown, no commentary:\n"
            '{"intent": "<one of: Billing, Technical, Account, Product, '
            'Complaint, Security, General>", "urgency": "<one of: Very Low, Low, '
            'Medium, High, Critical>"}\n'
            "Pick the single best category; use General only when none of the "
            "others clearly fit. Use Critical only for security breaches or full "
            "service outages; High for blocked access, money problems, or strong "
            "urgency; Very Low for FYI notes, feedback, or feature requests where "
            "nothing needs action soon."
        )
        try:
            raw = self._llm(text, system=system, max_tokens=60, temperature=0.0)
            data = self._parse_json(raw)
            if data and data.get("intent") in INTENTS \
                    and data.get("urgency") in URGENCY_LEVELS:
                return {"intent": data["intent"], "urgency": data["urgency"]}
            log.warning("LLM returned unusable classification: %r", raw)
        except Exception as e:
            log.error("LLM classify failed: %s", e)
        return None

    #rule-based fallback
    def _rule_classify(self, low):
        scores = {intent: 0 for intent in INTENTS}
        for intent, kws in INTENT_KEYWORDS.items():
            for kw in kws:
                if kw in low:
                    scores[intent] += 1
        intent = max(scores, key=scores.get)
        if scores[intent] == 0:
            intent = "General"
        urgency = "Medium"
        if any(kw in low for kw in LOW_PRIORITY_SIGNALS):
            urgency = "Very Low"
        return {"intent": intent, "urgency": urgency}

    #routing: department depends on intent + escalation STATE, not intent alone.
    #Fresh / low-priority complaints go to General Support; only complaints that
    #show repeat-contact / unresolved signals reach the Escalations team.
    def _route(self, intent, low, signals):
        # 1. Detect ALL intents from keywords
        matched_intents = [
            i for i, kws in INTENT_KEYWORDS.items()
            if kws and any(kw in low for kw in kws)
        ]

        # Always include LLM intent
        if intent and intent not in matched_intents and intent != "General":
            matched_intents.append(intent)

        matched_intents = list(dict.fromkeys(matched_intents))
        signals.append(f"matched_intents: {matched_intents}")

        # 2. Security always wins — no LLM needed
        if "Security" in matched_intents:
            signals.append("security -> Security & Trust")
            return DEPARTMENT_MAP["Security"]

        # 3. Escalation signals → Customer Relations — no LLM needed
        if any(kw in low for kw in ESCALATION_SIGNALS):
            signals.append("escalation -> Customer Relations")
            return DEPARTMENT_MAP["Complaint"]

        # 4. Single intent → direct mapping, no LLM needed
        if len(matched_intents) == 1:
            single = matched_intents[0]
            signals.append(f"single:{single} -> {DEPARTMENT_MAP.get(single)}")
            return DEPARTMENT_MAP.get(single, DEPARTMENT_MAP["General"])

        # 5. Multiple intents → ask LLM to decide
        if self._llm and len(matched_intents) > 1:
            department = self._llm_route(low, matched_intents, signals)
            if department:
                return department

        # 6. Fallback → General Support
        signals.append(f"multi/no_match -> General Support")
        return DEPARTMENT_MAP["General"]


    def _llm_route(self, text, matched_intents, signals):
        # 3+ intents → General directly, no LLM call needed
        if len(matched_intents) >= 3:
            signals.append("3+intents -> General Support")
            return DEPARTMENT_MAP["General"]

        dept_options = {i: DEPARTMENT_MAP[i] for i in matched_intents if i in DEPARTMENT_MAP}
        
        system = (
            "You are a customer support routing agent. "
            "Your job is to pick the SINGLE most appropriate department. "
            "IMPORTANT: If the ticket has 2 or more distinct issues from different departments, "
            "you MUST reply with: General Support Team. "
            "Only pick a specific department if ONE issue clearly dominates the ticket."
        )
        prompt = (
            f"Ticket: \"{text}\"\n\n"
            f"Detected issue types: {', '.join(matched_intents)}\n\n"
            f"Available departments:\n"
            + "\n".join(f"- {dept}" for dept in dept_options.values()) +
            f"\n- General Support Team\n\n"
            f"Which single department should handle this? "
            f"If 2 issues are equally important, reply: General Support Team"
        )

        try:
            raw = self._llm(prompt, system=system, max_tokens=30, temperature=0.0).strip()
            for dept in list(dept_options.values()) + ["General Support Team"]:
                if dept.lower() in raw.lower():
                    signals.append(f"llm_route:{raw} -> {dept}")
                    return dept
            signals.append(f"llm_route:no_match({raw}) -> General Support")
            return DEPARTMENT_MAP["General"]
        except Exception as e:
            signals.append(f"llm_route:failed({e})")
            return None
    
    #helpers
    def _urgency_floor(self, low, signals):
        floor = None
        for level in ("Critical", "High"):
            for kw in URGENCY_SIGNALS[level]:
                if kw in low:
                    signals.append(f"{kw} -> {level}")
                    if floor is None or URGENCY_RANK[level] > URGENCY_RANK[floor]:
                        floor = level
                    break
            if floor == "Critical":
                break
            
        # Escalation Critical
        if any(kw in low for kw in ESCALATION_SIGNALS_CRITICAL):
            signals.append("escalation_critical -> floor Critical")
            if floor is None or URGENCY_RANK["Critical"] > URGENCY_RANK[floor]:
                floor = "Critical"

        # Escalation High
        elif any(kw in low for kw in ESCALATION_SIGNALS_HIGH):
            signals.append("escalation_high -> floor High")
            if floor is None or URGENCY_RANK["High"] > URGENCY_RANK[floor]:
                floor = "High"
            
        return floor

    def _apply_rag(self, urgency, articles, signals):

        base = URGENCY_RANK[urgency]
        best_rank = float(base)
        best_doc = None

        for a in articles or []:
            if not isinstance(a, dict):
                continue
            score = a.get("score")
            level = a.get("urgency")
            if score is None or level not in URGENCY_LEVELS:
                continue
            doc_rank = URGENCY_RANK[level]
            if doc_rank <= base:
                continue
            w = self._relevance_weight(score)
            if w <= 0:
                continue 
            blended = base + w * (doc_rank - base)
            if blended > best_rank:
                best_rank = blended
                best_doc = (a.get("title", "?"), score, level, w)


        final = int(best_rank + 0.5)
        final = max(0, min(final, len(URGENCY_LEVELS) - 1))
        if best_doc:
            title, score, level, w = best_doc
            signals.append(f"kb:{title} ({score:.0f}, w={w:.2f}) -> {level}")
        return URGENCY_LEVELS[final]

    @staticmethod
    def _relevance_weight(score):

        if score <= SIM_MIN:
            return 0.0
        if score >= SIM_MAX:
            return 1.0
        return (score - SIM_MIN) / (SIM_MAX - SIM_MIN)

    #financial impact
    def _apply_financial_impact(self, urgency, low, signals):

        amount = self._max_amount(low)
        if amount is not None and amount >= LARGE_AMOUNT:
            signals.append(f"financial:large_amount(~{amount:.0f}) -> floor High")
            return self._raise_to(urgency, "High")
        if any(kw in low for kw in FINANCIAL_KEYWORDS):
            signals.append("financial:money_harm -> floor Medium")
            return self._raise_to(urgency, "Medium")
        return urgency

    @staticmethod
    def _max_amount(low):

        vals = []
        for rx in (_AMOUNT_SYMBOL, _AMOUNT_WORDS):
            for m in rx.finditer(low):
                try:
                    vals.append(float(m.group(1).replace(",", "")))
                except ValueError:
                    pass
        return max(vals) if vals else None

    #multi-issue
    def _apply_multi_issue(self, urgency, low, signals):

        n = self._count_issue_types(low)
        if n >= 2:
            signals.append(f"multi_issue:{n}_categories -> floor High")
            return self._raise_to(urgency, "High")
        return urgency

    @staticmethod
    def _count_issue_types(low):

        return sum(
            1 for kws in INTENT_KEYWORDS.values()
            if any(kw in low for kw in kws)
        )

    @staticmethod
    def _bump(urgency):
        idx = min(URGENCY_RANK[urgency] + 1, len(URGENCY_LEVELS) - 1)
        return URGENCY_LEVELS[idx]

    @staticmethod
    def _raise_to(urgency, floor):

        if URGENCY_RANK[floor] > URGENCY_RANK[urgency]:
            return floor
        return urgency

    @staticmethod
    def _parse_json(raw):
        if not raw:
            return None
        s = raw.strip().replace("```json", "").replace("```", "").strip()
        start, end = s.find("{"), s.rfind("}")
        if start != -1 and end != -1:
            s = s[start:end + 1]
        try:
            return json.loads(s)
        except Exception:
            return None



if __name__ == "__main__":
    samples = [
        "I was charged twice for my subscription and now my account is locked. "
        "I need this fixed urgently.",
        "Hi, just wondering if your Pro plan supports exporting to CSV?",
        "Someone hacked my account and made unauthorized purchases!!",
        "The dashboard keeps crashing with a 500 error every time I refresh.",
        "This is the third time I've contacted you and no one helps. Absolutely "
        "unacceptable service, I want to speak to a manager.",
        "I'm disappointed - the latest update made the app feel a bit clunky.",
        "Just a suggestion, no rush - it'd be nice to have a dark mode someday.",
        "I was incorrectly charged $4,500 on my card this morning.",
        "The app keeps crashing, I can't log in, and I was double charged.",
        "Hello, I'm not sure who to contact - I just need some help please.",
    ]
    clf = Classifier()
    for t in samples:
        r = clf.classify(t)
        print(f"\n{t[:60]}...")
        print(f"  -> {r['intent']:9} | {r['urgency']:8} | {r['department']:32} "
              f"| SLA {r['sla']}")
        if r["signals"]:
            print(f"     signals: {r['signals']}")


    print("\n--- weighted RAG: score drives how far urgency is pulled ---")
    ticket = "My payments page has been spinning for an hour and won't load."
    for score in (62, 75, 86, 95):
        rag_hits = [
            {"title": "Billing FAQ",            "urgency": "Low",      "score": 30},
            {"title": "Payment Gateway Outage", "urgency": "Critical", "score": score},
        ]
        r = clf.classify(ticket, articles=rag_hits)
        sig = r["signals"][0] if r["signals"] else "(KB ignored)"
        print(f"  outage match score {score:>3} -> urgency {r['urgency']:8} | {sig}")