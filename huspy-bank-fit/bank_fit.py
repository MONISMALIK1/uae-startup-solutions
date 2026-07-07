"""
Huspy — Bank Fit: an explainable pre-underwriting engine for UAE mortgages.

THE PROBLEM (researched, not assumed — Huspy's own Trustpilot page)
"Applied and was rejected without any explanation or follow-up." A mortgage
rejection in the UAE is rarely random: CBUAE publishes the hard rules (50%
DBR cap, LTV bands by property value and buyer profile, age at maturity) and
each bank layers known overlays (minimum salary, employer listing status,
self-employed vintage). A file rejected "without explanation" usually went to
a bank it could never pass — costing the client weeks, an AECB credit pull,
and sometimes the property itself.

THE FIX
Run the file against CBUAE hard rules, then every bank's overlay, BEFORE
submission. Per bank the answer is one of:
  ELIGIBLE                 submit with confidence
  ELIGIBLE_WITH_CONDITIONS a named, actionable lever ("raise down payment by
                           AED X to clear LTV", "add co-borrower to clear DBR")
  INELIGIBLE               a structural reason no lever fixes ("loan would end
                           after age 65")
Advisors get a ranked bank list so AECB pulls are spent only on likely
approvals; clients get the WHY before a rejection instead of never.

Run: python3 bank_fit.py   (zero dependencies, Python 3.10+)
"""
from __future__ import annotations

from dataclasses import dataclass

# CBUAE hard rules (published)
DBR_CAP = 0.50                    # debt burden ratio cap
MAX_AGE_AT_MATURITY_EMPLOYED = 65
MAX_AGE_AT_MATURITY_SELF_EMP = 70
LTV_CAP_EXPAT_FIRST_UNDER_5M = 0.80
LTV_CAP_EXPAT_FIRST_OVER_5M = 0.70


@dataclass
class Applicant:
    name: str
    age: int
    monthly_income_aed: float
    monthly_debt_aed: float       # existing obligations incl. new EMI estimate
    self_employed: bool
    self_employed_years: float
    employer_listed: bool         # on banks' approved-employer lists
    property_value_aed: float
    down_payment_aed: float
    tenor_years: int


@dataclass
class Bank:
    name: str
    min_salary_aed: float
    requires_listed_employer: bool
    min_self_employed_years: float


BANKS = [
    Bank("Emirates NBD", 15_000, False, 3.0),
    Bank("FAB", 20_000, True, 3.0),
    Bank("Mashreq", 12_000, False, 2.0),
    Bank("ADCB", 15_000, True, 3.0),
    Bank("RAKBANK", 10_000, False, 1.0),
]


@dataclass
class Verdict:
    bank: str
    decision: str           # ELIGIBLE | ELIGIBLE_WITH_CONDITIONS | INELIGIBLE
    reasons: list[str]


def _cbuae_checks(a: Applicant) -> tuple[list[str], list[str]]:
    """Returns (structural_failures, fixable_conditions) under CBUAE rules."""
    structural, fixable = [], []

    age_cap = MAX_AGE_AT_MATURITY_SELF_EMP if a.self_employed else MAX_AGE_AT_MATURITY_EMPLOYED
    if a.age + a.tenor_years > age_cap:
        max_tenor = age_cap - a.age
        if max_tenor >= 5:
            fixable.append(f"cut tenor to {max_tenor}y so the loan ends by age {age_cap}")
        else:
            structural.append(f"loan would end at age {a.age + a.tenor_years} (cap {age_cap}); "
                              f"max viable tenor is {max_tenor}y — not workable")

    ltv_cap = (LTV_CAP_EXPAT_FIRST_UNDER_5M if a.property_value_aed <= 5_000_000
               else LTV_CAP_EXPAT_FIRST_OVER_5M)
    loan = a.property_value_aed - a.down_payment_aed
    ltv = loan / a.property_value_aed
    if ltv > ltv_cap:
        needed = loan - ltv_cap * a.property_value_aed
        fixable.append(f"raise down payment by AED {needed:,.0f} to clear the {ltv_cap:.0%} LTV cap")

    dbr = a.monthly_debt_aed / a.monthly_income_aed
    if dbr > DBR_CAP:
        gap = a.monthly_debt_aed - DBR_CAP * a.monthly_income_aed
        fixable.append(f"reduce obligations by AED {gap:,.0f}/mo (or add co-borrower) "
                       f"to clear the 50% DBR cap (currently {dbr:.0%})")
    return structural, fixable


def assess(a: Applicant) -> list[Verdict]:
    structural, fixable = _cbuae_checks(a)
    verdicts = []
    for b in BANKS:
        reasons = list(structural)
        conditions = list(fixable)
        if a.monthly_income_aed < b.min_salary_aed:
            reasons.append(f"income AED {a.monthly_income_aed:,.0f} below {b.name} "
                           f"minimum AED {b.min_salary_aed:,.0f}")
        if b.requires_listed_employer and not a.self_employed and not a.employer_listed:
            reasons.append(f"{b.name} requires an approved-list employer")
        if a.self_employed and a.self_employed_years < b.min_self_employed_years:
            reasons.append(f"{b.name} needs {b.min_self_employed_years:.0f}y+ self-employed "
                           f"vintage (has {a.self_employed_years:.0f}y)")

        if reasons:
            verdicts.append(Verdict(b.name, "INELIGIBLE", reasons))
        elif conditions:
            verdicts.append(Verdict(b.name, "ELIGIBLE_WITH_CONDITIONS", conditions))
        else:
            verdicts.append(Verdict(b.name, "ELIGIBLE", ["clears CBUAE rules and all overlays"]))
    order = {"ELIGIBLE": 0, "ELIGIBLE_WITH_CONDITIONS": 1, "INELIGIBLE": 2}
    return sorted(verdicts, key=lambda v: order[v.decision])


APPLICANTS = [
    Applicant("Ravi (salaried, listed employer)", 34, 28_000, 11_000, False, 0, True, 1_800_000, 400_000, 25),
    Applicant("Lina (salaried, unlisted employer)", 41, 17_000, 9_500, False, 0, False, 1_200_000, 200_000, 20),
    Applicant("Tarek (self-employed 2y)", 52, 45_000, 18_000, True, 2.0, False, 3_500_000, 600_000, 20),
]

if __name__ == "__main__":
    print("=" * 78)
    print("Huspy · Bank Fit — the WHY before the rejection, not never")
    print("=" * 78)
    for a in APPLICANTS:
        print(f"\n{a.name} — property AED {a.property_value_aed:,.0f}, "
              f"down AED {a.down_payment_aed:,.0f}, tenor {a.tenor_years}y")
        for v in assess(a):
            print(f"  {v.decision:<26} {v.bank}")
            for r in v.reasons:
                print(f"      - {r}")
