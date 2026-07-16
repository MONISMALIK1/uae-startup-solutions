"""
Flow48 — Clear Decline: explainable RBF eligibility with a path back.

THE PROBLEM (researched, not assumed)
Flow48 (Dubai, USD 69M Series A, Feb 2025) promises SME financing decisions
in 24-48 hours against future revenue — published floor: at least one year
of trading history and USD 100K annual revenue. Decision speed at that scale
produces a growing pile of fast, unexplained "no"s. Yet many declines are
FIXABLE: two more months of trading history, one customer slightly too
dominant, a requested amount just past the affordability line. Untold, the
SME churns forever and the acquisition spend that brought it is burned —
in three markets and counting.

THE FIX
Every application leaves with a verdict AND a path:
  ELIGIBLE      fund at the requested amount.
  CONDITIONS    only fixable failures — every lever is named, the CHEAPEST
                one is quantified, and where affordability is the binder the
                engine computes a COUNTER-OFFER amount fundable today.
  INELIGIBLE    structural (excluded sector, sustained revenue decline) —
                an honest no with the reason, no false hope.
Every non-approval carries a computed RE-ACTIVATION DATE — the first date
the binding condition can be true — so declines re-enter the funnel as a
scheduled pipeline instead of churn.

Run: python3 clear_decline.py   (zero dependencies, Python 3.10+)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import mean, pstdev

TODAY = date(2026, 7, 16)  # pinned so the demo output is reproducible

# Eligibility rules (Flow48's published floors, plus standard RBF underwriting
# lines — thresholds are illustrative and documented in the README)
MIN_MONTHS_TRADING = 12
MIN_ANNUAL_REVENUE_AED = 367_000     # ~USD 100K, their published floor
MAX_REVENUE_CV = 0.35                # coefficient of variation of monthly revenue
MAX_TOP_CUSTOMER_SHARE = 0.40        # concentration cap
MAX_PAYMENT_LOAD = 0.30              # (existing debt service + new repayment) / avg monthly revenue
FLAT_FEE_RATE = 0.10                 # illustrative flat RBF fee on the advance
MIN_TICKET_AED = 50_000              # below this a counter-offer is not worth writing
DECLINE_TREND_FLOOR = 0.70           # last-3-months avg below 70% of first-3 = structural decline
EXCLUDED_SECTORS = {"crypto", "gambling", "weapons"}


@dataclass
class Applicant:
    name: str
    sector: str
    monthly_revenues_aed: list[float]   # oldest first; length = months trading
    top_customer_share: float           # 0..1 share of revenue from largest customer
    existing_debt_service_aed_mo: float
    requested_aed: float
    term_months: int


@dataclass
class Lever:
    """A named, quantified action that flips one failed condition."""
    action: str
    months_to_ready: float              # 0 = actionable today
    ready_date: date


@dataclass
class Decision:
    name: str
    verdict: str                        # ELIGIBLE | CONDITIONS | INELIGIBLE
    reasons: list[str] = field(default_factory=list)
    levers: list[Lever] = field(default_factory=list)
    counter_offer_aed: float | None = None
    reactivation_date: date | None = None


def _months_from_now(k: float) -> date:
    return TODAY + timedelta(days=round(30.44 * k))


def _monthly_repayment(amount: float, term_months: int) -> float:
    return amount * (1 + FLAT_FEE_RATE) / term_months


def assess(a: Applicant) -> Decision:
    revs = a.monthly_revenues_aed
    n = len(revs)
    avg_rev = mean(revs)
    recent = mean(revs[-3:]) if n >= 3 else avg_rev
    opening = mean(revs[:3]) if n >= 6 else avg_rev

    structural: list[str] = []
    levers: list[Lever] = []
    reasons: list[str] = []
    counter_offer: float | None = None

    # --- structural rules: no lever a responsible lender can offer -----------
    if a.sector.lower() in EXCLUDED_SECTORS:
        structural.append(f"sector '{a.sector}' is on the exclusion list")

    if n >= 6 and recent < DECLINE_TREND_FLOOR * opening:
        drop = 1 - recent / opening
        structural.append(
            f"sustained revenue decline: last-3-month average is {drop:.0%} below "
            f"the opening quarter — advancing against falling revenue is not a lever we offer")

    if structural:
        return Decision(a.name, "INELIGIBLE", reasons=structural)

    # --- fixable rules: each failure produces a named, dated lever -----------

    # 1. Trading history — the date it fixes itself is exactly computable.
    if n < MIN_MONTHS_TRADING:
        needed = MIN_MONTHS_TRADING - n
        ready = _months_from_now(needed)
        reasons.append(f"trading history {n}mo, floor {MIN_MONTHS_TRADING}mo")
        levers.append(Lever(
            f"keep trading — history reaches {MIN_MONTHS_TRADING}mo on {ready}",
            needed, ready))

    # 2. Revenue floor — if growth is positive, compute the crossing month.
    annualized = avg_rev * 12
    if annualized < MIN_ANNUAL_REVENUE_AED:
        reasons.append(f"annualized revenue AED {annualized:,.0f}, "
                       f"floor AED {MIN_ANNUAL_REVENUE_AED:,.0f}")
        growth = (recent / opening) ** (1 / max(1, n - 3)) if n >= 6 and opening > 0 else 1.0
        if growth > 1.005:
            k = math.ceil(math.log(MIN_ANNUAL_REVENUE_AED / (recent * 12))
                          / math.log(growth))
            k = max(1, min(k, 12))
            levers.append(Lever(
                f"current growth ({growth - 1:+.1%}/mo) crosses the floor in ~{k}mo",
                k, _months_from_now(k)))
        else:
            target_mo = MIN_ANNUAL_REVENUE_AED / 12
            levers.append(Lever(
                f"grow monthly run-rate to AED {target_mo:,.0f}/mo — flat trend, "
                f"default review in 6mo", 6, _months_from_now(6)))

    # 3. Volatility — needs a demonstrated stable quarter.
    cv = pstdev(revs) / avg_rev if avg_rev > 0 else 0.0
    if cv > MAX_REVENUE_CV:
        reasons.append(f"revenue volatility CV {cv:.2f}, cap {MAX_REVENUE_CV:.2f}")
        levers.append(Lever(
            "hold 3 consecutive months within the volatility cap",
            3, _months_from_now(3)))

    # 4. Concentration — quantify the revenue that dilutes the top customer.
    if a.top_customer_share > MAX_TOP_CUSTOMER_SHARE:
        add_needed = avg_rev * (a.top_customer_share / MAX_TOP_CUSTOMER_SHARE - 1)
        reasons.append(f"top customer {a.top_customer_share:.0%} of revenue, "
                       f"cap {MAX_TOP_CUSTOMER_SHARE:.0%}")
        levers.append(Lever(
            f"add AED {add_needed:,.0f}/mo from other customers to dilute the "
            f"top account below {MAX_TOP_CUSTOMER_SHARE:.0%}", 3, _months_from_now(3)))

    # 5. Affordability — the binder where a COUNTER-OFFER beats a decline.
    load = (a.existing_debt_service_aed_mo
            + _monthly_repayment(a.requested_aed, a.term_months)) / avg_rev
    if load > MAX_PAYMENT_LOAD:
        reasons.append(f"payment load {load:.0%} of monthly revenue, "
                       f"cap {MAX_PAYMENT_LOAD:.0%}")
        headroom = MAX_PAYMENT_LOAD * avg_rev - a.existing_debt_service_aed_mo
        max_fundable = headroom * a.term_months / (1 + FLAT_FEE_RATE)
        max_fundable = 5_000 * math.floor(max_fundable / 5_000)
        if max_fundable >= MIN_TICKET_AED:
            counter_offer = max_fundable
            levers.append(Lever(
                f"counter-offer: AED {max_fundable:,.0f} over {a.term_months}mo "
                f"is fundable today", 0, TODAY))
        else:
            gap = a.existing_debt_service_aed_mo - MAX_PAYMENT_LOAD * avg_rev
            levers.append(Lever(
                f"reduce existing debt service by AED {max(gap, 0):,.0f}/mo "
                f"before any viable ticket", 3, _months_from_now(3)))

    if not reasons:
        return Decision(a.name, "ELIGIBLE",
                        reasons=["all rules pass at the requested amount"])

    # Re-activation = the date EVERY failed condition can be true; the cheapest
    # lever is what the SME is told to act on first.
    levers.sort(key=lambda l: l.months_to_ready)
    return Decision(a.name, "CONDITIONS", reasons=reasons, levers=levers,
                    counter_offer_aed=counter_offer,
                    reactivation_date=max(l.ready_date for l in levers))


# --------------------------------------------------------------------------
# Demo portfolio — synthetic, one applicant per decision path
# --------------------------------------------------------------------------
APPLICANTS = [
    Applicant("Nashmi Trading LLC", "wholesale",
              [95, 102, 98, 110, 105, 112, 108, 115, 118, 114, 120, 122],
              0.22, 4_000, 300_000, 12),
    Applicant("Dune Cafe Group", "hospitality",
              [60, 64, 62, 66, 65, 68, 70, 69, 72],
              0.15, 2_000, 150_000, 12),
    Applicant("Sahab Logistics", "logistics",
              [140, 150, 138, 155, 149, 158, 152, 160, 156, 162, 159, 165],
              0.30, 18_000, 900_000, 12),
    Applicant("Retail Basket LLC", "retail",
              [40, 95, 38, 100, 42, 105, 45, 98, 41, 102, 44, 99],
              0.55, 3_000, 250_000, 12),
    Applicant("ChainYield Ltd", "crypto",
              [200, 210, 220, 205, 215, 225, 230, 228, 232, 235, 238, 240],
              0.20, 0, 500_000, 12),
    Applicant("Marina Print House", "printing",
              [90, 88, 85, 80, 74, 68, 60, 55, 52, 48, 45, 41],
              0.25, 5_000, 200_000, 12),
    Applicant("Lulwa Beauty", "services",
              [18, 19, 21, 22, 24, 26, 27, 29, 31, 32, 34, 36],
              0.10, 500, 100_000, 12),
    Applicant("Falak Facilities", "facilities management",
              [110, 108, 112, 109, 111, 113, 110, 114, 112, 115, 113, 116],
              0.38, 6_000, 320_000, 12),
]
# revenues entered in AED thousands for readability — scale up:
for _a in APPLICANTS:
    _a.monthly_revenues_aed = [r * 1_000 for r in _a.monthly_revenues_aed]


def main() -> None:
    print(f"Flow48 Clear Decline — run date {TODAY}")
    print("=" * 78)
    decisions = [assess(a) for a in APPLICANTS]

    for a, d in zip(APPLICANTS, decisions):
        print(f"\n[{d.verdict}] {d.name} — requested AED {a.requested_aed:,.0f} "
              f"/ {a.term_months}mo")
        for r in d.reasons:
            print(f"  - {r}")
        if d.levers:
            cheapest = d.levers[0]
            print(f"  cheapest lever: {cheapest.action}")
            for l in d.levers[1:]:
                print(f"  also needed:    {l.action}")
        if d.counter_offer_aed:
            print(f"  >> counter-offer available today: AED {d.counter_offer_aed:,.0f}")
        if d.reactivation_date:
            print(f"  re-activation: {d.reactivation_date} (auto re-check scheduled)")

    # ---- portfolio view: the decline pile priced as a pipeline --------------
    conds = [d for d in decisions if d.verdict == "CONDITIONS"]
    inel = [d for d in decisions if d.verdict == "INELIGIBLE"]
    non_approvals = len(conds) + len(inel)
    print("\n" + "=" * 78)
    print("PORTFOLIO: the decline pile as a pipeline")
    print(f"  applications: {len(decisions)}  |  eligible now: "
          f"{sum(d.verdict == 'ELIGIBLE' for d in decisions)}  |  "
          f"conditional: {len(conds)}  |  structural: {len(inel)}")
    if non_approvals:
        print(f"  recoverable share of non-approvals: "
              f"{len(conds) / non_approvals:.0%}")
    by_month: dict[str, list[str]] = {}
    for d in conds:
        by_month.setdefault(str(d.reactivation_date)[:7], []).append(d.name)
    for month in sorted(by_month):
        names = ", ".join(by_month[month])
        print(f"  {month}: {len(by_month[month])} file(s) re-enter — {names}")


if __name__ == "__main__":
    main()
