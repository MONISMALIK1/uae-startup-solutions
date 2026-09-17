"""
Tawazun — care triage for diabetic members on a UAE basic health plan.

THE RESEARCHED PROBLEM
----------------------
UAE adult diabetes prevalence is 20.7% (IDF) — roughly 1.6 million diabetic
adults. Mandatory health insurance extended UAE-wide on 1 January 2025,
reaching private-sector and domestic workers across the Northern Emirates
with basic packages from ~AED 320/year, an AED 150,000 cap, and chronic
conditions covered with no waiting period.

Clinical outcomes in this exact market are settled: GluCare.Health's
published data shows HbA1c reductions of -1.7% to -2.38% at 90 days, with
*interaction count* independently predicting improvement after adjusting for
age, BMI, medication and baseline control (PubMed 41356012). More human
contact produces better control.

THE CONSTRAINT THAT MAKES THIS A DIFFERENT PRODUCT
--------------------------------------------------
That result came from 11+ interactions per 90 days, in a premium clinic, with
affluent self-selected patients. At AED 320 of annual premium, a programme
budget is perhaps AED 30-60 per member per year. One premium consultation
exceeds a member's entire annual premium.

So you cannot buy the outcome with human contact. If you can afford two
interactions per quarter instead of eleven, the entire product is deciding
WHICH TWO, FOR WHOM, AND WHEN.

That is this engine.

WHAT IT DOES
------------
Ranks a diabetic cohort against a hard capacity budget and emits, for each
member, one of four dispositions — each with named reasons and a computed
contact-by date:

  OUTREACH             a coach call can plausibly fix this; the lever is named
  CLINICAL_ESCALATION  a coach call cannot fix this; it needs a clinician
  MONITOR              no action indicated this cycle, and why
  INSUFFICIENT_DATA    the record cannot support a decision; says so

DESIGN REASONING
----------------
* Structural vs fixable. A member with a 40-day refill gap has a lever: call
  them. A member in DKA-range hyperglycaemia does not — routing them to a
  health coach wastes the contact and delays care. Those need different
  actions, so they are different dispositions.

* Capacity is a hard input, not an afterthought. The engine is told how many
  contacts it may spend and spends them on the highest expected-value members.
  Anything it cannot fund is emitted as DEFERRED with the reason, never
  silently dropped — an unfunded high-risk member is the single most important
  thing for a payer to see.

* Clinical escalations are never rationed. They bypass the coaching budget
  entirely; a capacity limit is a commercial constraint and must not become a
  clinical one.

* Insufficient data is a real answer. A member with no recent HbA1c and no
  claims history is not low-risk — they are unknown, and the engine says so
  rather than scoring them as healthy.

* Every threshold is published here and calibratable. These are ILLUSTRATIVE
  defaults, not clinical guidance. Production calibration would fit them to
  the payer's own cohort and admission history.

Zero dependencies. Python 3.10+.  Run:  python3 care_triage.py
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

# --------------------------------------------------------------------------
# Thresholds. Illustrative, published, calibratable. Not clinical guidance.
# --------------------------------------------------------------------------

HBA1C_ESCALATE = 10.0        # % — very poor control; needs a clinician
HBA1C_HIGH = 8.5             # % — above target, coachable
HBA1C_TARGET = 7.0           # % — at or below is controlled
HBA1C_STALE_DAYS = 240       # no HbA1c in this long = we do not know

REFILL_GAP_DAYS = 30         # days past expected refill = adherence lever
REFILL_GAP_SEVERE = 60       # long enough to imply real discontinuation

RECENT_ADMISSION_DAYS = 90   # an admission this recent dominates everything

# Points. Higher = contact sooner.
POINTS = {
    "recent_admission": 40,
    "hba1c_rising": 25,
    "hba1c_high": 20,
    "refill_gap": 25,
    "refill_gap_severe": 15,   # additive on top of refill_gap
    "no_engagement": 10,
}

# How quickly each disposition must be actioned.
CONTACT_SLA_DAYS = {
    "CLINICAL_ESCALATION": 2,
    "OUTREACH": 14,
    "DEFERRED": 90,
    "MONITOR": 90,
    "INSUFFICIENT_DATA": 30,
}


@dataclass
class Member:
    """One diabetic member. Every field may be absent — absence is a fact."""
    member_id: str
    name: str
    hba1c: float | None = None            # most recent, %
    hba1c_date: date | None = None
    hba1c_previous: float | None = None   # prior reading, for trend
    days_since_refill_due: int | None = None
    last_admission_days_ago: int | None = None
    contacts_last_quarter: int = 0


@dataclass
class Disposition:
    member_id: str
    name: str
    disposition: str
    score: int
    reasons: list[str] = field(default_factory=list)
    lever: str | None = None       # what a contact would actually change
    contact_by: date | None = None


# --------------------------------------------------------------------------
# Assessment — deterministic, explainable, one member at a time
# --------------------------------------------------------------------------

def assess(m: Member, today: date) -> Disposition:
    reasons: list[str] = []
    score = 0

    # --- Can we decide at all? --------------------------------------------
    hba1c_stale = (
        m.hba1c is None
        or m.hba1c_date is None
        or (today - m.hba1c_date).days > HBA1C_STALE_DAYS
    )
    if hba1c_stale and m.days_since_refill_due is None and m.last_admission_days_ago is None:
        return Disposition(
            m.member_id, m.name, "INSUFFICIENT_DATA", 0,
            reasons=["no HbA1c within "
                     f"{HBA1C_STALE_DAYS} days, no pharmacy record, no claims "
                     "history — the record cannot support a decision"],
            lever="obtain a current HbA1c before triaging this member",
            contact_by=today + timedelta(days=CONTACT_SLA_DAYS["INSUFFICIENT_DATA"]),
        )

    # --- Clinical escalation bypasses everything, including budget --------
    if m.hba1c is not None and not hba1c_stale and m.hba1c >= HBA1C_ESCALATE:
        return Disposition(
            m.member_id, m.name, "CLINICAL_ESCALATION",
            score=100,
            reasons=[f"HbA1c {m.hba1c:.1f}% is at or above the "
                     f"{HBA1C_ESCALATE:.1f}% escalation threshold — a coaching "
                     "call cannot address this"],
            lever="clinician review, not health coaching",
            contact_by=today + timedelta(days=CONTACT_SLA_DAYS["CLINICAL_ESCALATION"]),
        )

    if m.last_admission_days_ago is not None and m.last_admission_days_ago <= 14:
        return Disposition(
            m.member_id, m.name, "CLINICAL_ESCALATION",
            score=100,
            reasons=[f"admitted {m.last_admission_days_ago} days ago — "
                     "post-discharge period carries the highest readmission risk"],
            lever="post-discharge clinical follow-up",
            contact_by=today + timedelta(days=CONTACT_SLA_DAYS["CLINICAL_ESCALATION"]),
        )

    # --- Score the coachable signals --------------------------------------
    lever = None

    if m.last_admission_days_ago is not None and m.last_admission_days_ago <= RECENT_ADMISSION_DAYS:
        score += POINTS["recent_admission"]
        reasons.append(f"admitted {m.last_admission_days_ago} days ago")
        lever = "post-admission adherence and follow-up check"

    if m.days_since_refill_due is not None and m.days_since_refill_due >= REFILL_GAP_DAYS:
        score += POINTS["refill_gap"]
        reasons.append(f"medication refill {m.days_since_refill_due} days overdue")
        lever = lever or "adherence call — establish why the refill lapsed"
        if m.days_since_refill_due >= REFILL_GAP_SEVERE:
            score += POINTS["refill_gap_severe"]
            reasons.append("gap long enough to imply discontinuation, not delay")

    if not hba1c_stale and m.hba1c is not None:
        if m.hba1c_previous is not None and m.hba1c > m.hba1c_previous:
            delta = m.hba1c - m.hba1c_previous
            if delta >= 0.5:
                score += POINTS["hba1c_rising"]
                reasons.append(f"HbA1c rising: {m.hba1c_previous:.1f}% to "
                               f"{m.hba1c:.1f}% (+{delta:.1f})")
                lever = lever or "review what changed since the last reading"
        if m.hba1c >= HBA1C_HIGH:
            score += POINTS["hba1c_high"]
            reasons.append(f"HbA1c {m.hba1c:.1f}% is above the "
                           f"{HBA1C_HIGH:.1f}% coaching threshold")
            lever = lever or "structured coaching on diet and adherence"
    elif hba1c_stale:
        reasons.append(f"no HbA1c within {HBA1C_STALE_DAYS} days — control unknown")
        lever = lever or "arrange a current HbA1c"

    if m.contacts_last_quarter == 0:
        score += POINTS["no_engagement"]
        reasons.append("no contact in the last quarter")

    # --- Nothing indicated -------------------------------------------------
    if score == 0:
        controlled = (m.hba1c is not None and m.hba1c <= HBA1C_TARGET)
        return Disposition(
            m.member_id, m.name, "MONITOR", 0,
            reasons=[f"HbA1c {m.hba1c:.1f}% at or below target "
                     f"{HBA1C_TARGET:.1f}%, no refill gap, no recent admission"
                     if controlled else
                     "no risk signal on the record this cycle"],
            lever=None,
            contact_by=today + timedelta(days=CONTACT_SLA_DAYS["MONITOR"]),
        )

    return Disposition(
        m.member_id, m.name, "OUTREACH", score,
        reasons=reasons, lever=lever,
        contact_by=today + timedelta(days=CONTACT_SLA_DAYS["OUTREACH"]),
    )


# --------------------------------------------------------------------------
# Capacity allocation — the part the AED 30-60/member constraint forces
# --------------------------------------------------------------------------

def allocate(members: list[Member], coaching_capacity: int,
             today: date) -> list[Disposition]:
    """Assess everyone, then spend a fixed coaching budget on the highest
    scores. Clinical escalations never consume coaching capacity.

    Anything that scored for outreach but could not be funded is returned as
    DEFERRED with its reasons intact. An unfunded high-risk member is the most
    important thing on a payer's report, so it is never silently dropped.
    """
    assessed = [assess(m, today) for m in members]

    outreach = [d for d in assessed if d.disposition == "OUTREACH"]
    outreach.sort(key=lambda d: (-d.score, d.member_id))

    for d in outreach[coaching_capacity:]:
        d.disposition = "DEFERRED"
        d.reasons.append(
            f"scored for outreach but coaching capacity ({coaching_capacity}) "
            f"was exhausted by higher-scoring members")
        d.contact_by = today + timedelta(days=CONTACT_SLA_DAYS["DEFERRED"])

    order = {"CLINICAL_ESCALATION": 0, "OUTREACH": 1, "DEFERRED": 2,
             "INSUFFICIENT_DATA": 3, "MONITOR": 4}
    assessed.sort(key=lambda d: (order[d.disposition], -d.score, d.member_id))
    return assessed


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

def report(dispositions: list[Disposition], capacity: int, today: date) -> str:
    L: list[str] = []
    L.append("")
    L.append("Tawazun — care triage")
    L.append(f"  cycle starting {today.isoformat()}   "
             f"coaching capacity: {capacity} contacts")
    L.append("")

    counts: dict[str, int] = {}
    for d in dispositions:
        counts[d.disposition] = counts.get(d.disposition, 0) + 1

    current = None
    for d in dispositions:
        if d.disposition != current:
            current = d.disposition
            L.append(f"  {current}  ({counts[current]})")
        L.append(f"    {d.member_id:<10} {d.name:<22} score {d.score:>3}   "
                 f"contact by {d.contact_by.isoformat() if d.contact_by else '--'}")
        for r in d.reasons:
            L.append(f"               - {r}")
        if d.lever:
            L.append(f"               lever: {d.lever}")
    L.append("")

    escalations = counts.get("CLINICAL_ESCALATION", 0)
    deferred = counts.get("DEFERRED", 0)
    L.append("  " + "   ".join(f"{v} {k.lower()}" for k, v in sorted(counts.items())))
    if escalations:
        L.append(f"  {escalations} clinical escalation(s) bypassed the coaching "
                 f"budget — a capacity limit must never become a clinical one")
    if deferred:
        L.append(f"  {deferred} member(s) scored for outreach and could not be "
                 f"funded — this is the number that sizes the programme")
    L.append("")
    L.append("  Thresholds are illustrative and published in this file. Production "
             "calibration would fit them")
    L.append("  to the payer's own cohort and admission history. Not clinical "
             "guidance.")
    L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------
# Synthetic cohort — every disposition exercised
# --------------------------------------------------------------------------

def sample_cohort(today: date) -> list[Member]:
    return [
        # Clinical escalation: HbA1c beyond what coaching can address
        Member("MBR-1001", "A. Rahman", hba1c=11.2,
               hba1c_date=today - timedelta(days=20), hba1c_previous=9.8,
               days_since_refill_due=15, contacts_last_quarter=1),

        # Clinical escalation: fresh discharge
        Member("MBR-1002", "S. Kumar", hba1c=8.9,
               hba1c_date=today - timedelta(days=40), hba1c_previous=8.7,
               last_admission_days_ago=9, contacts_last_quarter=0),

        # High-value outreach: admission + severe refill gap + rising
        Member("MBR-1003", "M. Fernandes", hba1c=9.1,
               hba1c_date=today - timedelta(days=35), hba1c_previous=8.2,
               days_since_refill_due=72, last_admission_days_ago=60,
               contacts_last_quarter=0),

        # Outreach: severe refill gap, otherwise stable
        Member("MBR-1004", "R. Thomas", hba1c=8.0,
               hba1c_date=today - timedelta(days=60), hba1c_previous=8.1,
               days_since_refill_due=65, contacts_last_quarter=1),

        # Outreach: rising trend above threshold
        Member("MBR-1005", "J. Silva", hba1c=8.8,
               hba1c_date=today - timedelta(days=25), hba1c_previous=7.9,
               days_since_refill_due=5, contacts_last_quarter=2),

        # Outreach: modest gap only — likely deferred at low capacity
        Member("MBR-1006", "P. Nair", hba1c=7.8,
               hba1c_date=today - timedelta(days=90), hba1c_previous=7.7,
               days_since_refill_due=34, contacts_last_quarter=1),

        # Monitor: controlled, no signal
        Member("MBR-1007", "H. Al Balushi", hba1c=6.6,
               hba1c_date=today - timedelta(days=45), hba1c_previous=6.8,
               days_since_refill_due=0, contacts_last_quarter=1),

        # Insufficient data: nothing on the record at all
        Member("MBR-1008", "N. Hassan", contacts_last_quarter=0),

        # Stale HbA1c but a live refill signal — still actionable
        Member("MBR-1009", "T. Abdullah",
               hba1c=7.4, hba1c_date=today - timedelta(days=300),
               days_since_refill_due=45, contacts_last_quarter=0),
    ]


def main() -> None:
    today = date(2026, 9, 17)
    # Deliberately tight: the whole point is that capacity is scarce.
    capacity = 3
    cohort = sample_cohort(today)
    print(report(allocate(cohort, capacity, today), capacity, today))


if __name__ == "__main__":
    main()
