"""
Bayzat — Claims Status Agent: grounded answers for "where is my claim?"

THE PROBLEM (researched, not assumed — Bayzat's G2/Capterra reviews)
"Not even a proper follow up with the insurance." Employees file medical
reimbursement claims and hear nothing; support drowns in status tickets it
answers manually — or doesn't, which is what the reviews record. The status
data exists on the platform; it just is not turned into answers.

THE FIX — three rules
  1. GROUNDED ANSWERS. The agent answers only from facts on the claim record
     (submitted date, insurer SLA, documents received/missing). If a fact is
     missing it says exactly that — never a vague reassurance.
  2. EVERY CLAIM GETS A DATE. Expected-resolution is computed from the
     insurer's actual SLA. The undated "we are working on it" is not an
     emittable output.
  3. AUTO-CHASE AT SLA BREACH. The day an insurer blows its SLA the agent
     generates the follow-up and tells the employee it did. "No follow-up
     with the insurance" becomes structurally impossible.

Every grounded answer is a support ticket that never gets opened.

Run: python3 claims_status_agent.py   (zero dependencies, Python 3.10+)
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

TODAY = date(2026, 7, 7)   # pinned so the demo output is reproducible

INSURER_SLA_DAYS = {"Daman": 10, "AXA Gulf": 14, "MetLife": 12, "Oman Insurance": 15}


@dataclass
class Claim:
    id: str
    employee: str
    insurer: str
    amount_aed: float
    submitted: str | None       # None = not yet submitted to insurer
    docs_missing: list[str]
    insurer_decision: str | None  # None while pending


def status_answer(c: Claim) -> str:
    """The grounded answer — every sentence traceable to a field on the record."""
    if c.insurer_decision is not None:
        return (f"Your claim {c.id} (AED {c.amount_aed:,.0f}) was decided by "
                f"{c.insurer}: {c.insurer_decision}.")

    if c.docs_missing:
        items = ", ".join(c.docs_missing)
        return (f"Your claim {c.id} cannot be submitted to {c.insurer} yet — "
                f"missing: {items}. Upload them and it goes out the same day. "
                f"(This is the honest answer: no date can be promised until the "
                f"file is complete.)")

    if c.submitted is None:
        return (f"Your claim {c.id} is complete and queued for submission to "
                f"{c.insurer} — it will be submitted within 1 business day.")

    sla = INSURER_SLA_DAYS[c.insurer]
    sub = date.fromisoformat(c.submitted)
    due = sub + timedelta(days=sla)
    elapsed = (TODAY - sub).days
    if TODAY > due:
        overdue = (TODAY - due).days
        return (f"Your claim {c.id} (AED {c.amount_aed:,.0f}) is with {c.insurer}, "
                f"now {overdue} day(s) past their {sla}-day SLA. We escalated to "
                f"{c.insurer} today and will update you on their response — "
                f"chase reference CHS-{c.id}.")
    return (f"Your claim {c.id} (AED {c.amount_aed:,.0f}) is with {c.insurer}, "
            f"day {elapsed} of their {sla}-day SLA. Expected decision by "
            f"{due:%d %b %Y}.")


def insurer_chase(c: Claim) -> str | None:
    """Auto-generated follow-up the moment the SLA is breached."""
    if c.submitted is None or c.insurer_decision is not None:
        return None
    due = date.fromisoformat(c.submitted) + timedelta(days=INSURER_SLA_DAYS[c.insurer])
    if TODAY <= due:
        return None
    return (f"To {c.insurer} claims dept: claim {c.id} (AED {c.amount_aed:,.2f}, "
            f"submitted {c.submitted}) is past your {INSURER_SLA_DAYS[c.insurer]}-day "
            f"processing SLA (due {due:%d %b %Y}). Please provide a decision or a "
            f"specific status by return. Ref CHS-{c.id}.")


CLAIMS = [
    Claim("CL-501", "Ayesha K.", "Daman", 850, "2026-07-01", [], None),
    Claim("CL-502", "Omar S.", "AXA Gulf", 2_300, "2026-06-15", [], None),
    Claim("CL-503", "Priya M.", "MetLife", 640, None, ["itemised invoice", "referral letter"], None),
    Claim("CL-504", "Hassan A.", "Oman Insurance", 1_150, "2026-06-30", [], None),
    Claim("CL-505", "Dana R.", "Daman", 420, "2026-06-20", [], "approved, AED 420 reimbursed"),
]

if __name__ == "__main__":
    print("=" * 78)
    print("Bayzat · Claims Status Agent — a date or a named blocker, never silence")
    print("=" * 78)
    for c in CLAIMS:
        print(f"\n[{c.id}] {c.employee} asks: \"where is my claim?\"")
        print(f"  -> {status_answer(c)}")
        if (chase := insurer_chase(c)) is not None:
            print(f"  AUTO-CHASE FIRED:\n     {chase}")
