"""
Sarwa — Withdrawal Clarity: surface the safeguard rules BEFORE the surprise.

THE PROBLEM (researched, not assumed — Sarwa's Trustpilot page)
Sarwa's reviews are mostly positive, but the negative ones share one shape:
withdrawals hitting rule-based safeguards the customer discovers only after
the fact — a first-time destination account adding silent verification days,
an international wire arriving $750 short from undisclosed correspondent
fees, a "processing" state with no date on it. For an investment platform,
"I can't get my money out" is the one review category that compounds.

THE FIX — the rules are already known to ops; surface them pre-submission
  1. PRE-SUBMISSION CHECK: run the withdrawal against every safeguard rule
     and show the verification delay before the user commits.
  2. NET-AMOUNT PREVIEW: correspondent/wire fees become a disclosed number,
     not a surprise shortfall on arrival.
  3. DATED ETA: every in-flight withdrawal carries a computed arrival date.
     The undated "processing" state is not an emittable output.

Run: python3 withdrawal_clarity.py   (zero dependencies, Python 3.10+)
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

TODAY = date(2026, 7, 7)   # pinned so the demo output is reproducible

BASE_PROCESSING_DAYS = 2          # internal processing
NEW_DESTINATION_VERIFY_DAYS = 3   # destination never funded the account
SETTLEMENT_DAYS = 2               # T+2 for unsettled sale proceeds
INTL_WIRE_DAYS = 3                # correspondent banking time
INTL_WIRE_FEE_USD = 35            # Sarwa-side wire fee
CORRESPONDENT_FEE_EST_USD = 25    # typical intermediary deduction, disclosed as estimate


@dataclass
class WithdrawalRequest:
    id: str
    client: str
    amount_usd: float
    destination_funded_before: bool   # has this bank account funded Sarwa before?
    cash_settled: bool                # sale proceeds already settled?
    international: bool


@dataclass
class Preview:
    request: WithdrawalRequest
    steps: list[str]
    total_days: int
    net_amount_usd: float

    @property
    def eta(self) -> date:
        return TODAY + timedelta(days=self.total_days)

    def explain(self) -> str:
        r = self.request
        out = [f"[{r.id}] {r.client} — withdraw USD {r.amount_usd:,.2f}"
               f"{' (international)' if r.international else ''}"]
        for s in self.steps:
            out.append(f"    - {s}")
        out.append(f"    NET TO ARRIVE: USD {self.net_amount_usd:,.2f} "
                   f"by {self.eta:%d %b %Y} ({self.total_days} business days)")
        return "\n".join(out)


def preview(r: WithdrawalRequest) -> Preview:
    """Everything below is a rule ops already applies — shown BEFORE submit."""
    steps, days, fees = [], BASE_PROCESSING_DAYS, 0.0
    steps.append(f"standard processing: {BASE_PROCESSING_DAYS} business days")

    if not r.cash_settled:
        days += SETTLEMENT_DAYS
        steps.append(f"sale proceeds not yet settled: +{SETTLEMENT_DAYS} days (T+2)")

    if not r.destination_funded_before:
        days += NEW_DESTINATION_VERIFY_DAYS
        steps.append(f"first withdrawal to this bank account: +{NEW_DESTINATION_VERIFY_DAYS} "
                     f"days verification (anti-fraud safeguard)")

    if r.international:
        days += INTL_WIRE_DAYS
        fees = INTL_WIRE_FEE_USD + CORRESPONDENT_FEE_EST_USD
        steps.append(f"international wire: +{INTL_WIRE_DAYS} days; fees USD {INTL_WIRE_FEE_USD} "
                     f"wire + ~USD {CORRESPONDENT_FEE_EST_USD} correspondent (estimate, disclosed)")

    return Preview(request=r, steps=steps, total_days=days,
                   net_amount_usd=round(r.amount_usd - fees, 2))


REQUESTS = [
    WithdrawalRequest("W-01", "Reem (UAE, repeat destination)", 5_000, True, True, False),
    WithdrawalRequest("W-02", "Marco (intl, first-time destination)", 12_000, False, True, True),
    WithdrawalRequest("W-03", "Sana (just sold, unsettled)", 3_200, True, False, False),
]

if __name__ == "__main__":
    print("=" * 78)
    print("Sarwa · Withdrawal Clarity — the delay and the fees BEFORE you commit")
    print("=" * 78)
    for r in REQUESTS:
        print()
        print(preview(r).explain())
    print()
    print("Same rules ops already applies — surfaced at submission time, so the")
    print("safeguard is a disclosure instead of a surprise. No undated states.")
