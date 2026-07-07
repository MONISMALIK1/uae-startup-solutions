"""
Mal — Shariah Guard: the grounding layer between an AI-native Islamic bank's
models and its customers.

THE CONSTRAINT (structural, not assumed)
An AI-native Islamic bank carries a double bind no other neobank has: every
product decision must survive Shariah-board and CBUAE Higher Shariah
Authority scrutiny, and a single hallucinated ruling — one invented fatwa
citation — would cost exactly the trust the brand is built on.

THE GOOD NEWS
Much of Shariah compliance is published, enumerable rules. AAOIFI equity
screens are numeric: impermissible income below 5% of revenue, interest-
bearing debt below 30% of market cap, interest-bearing securities below 30%
of market cap. That is the exact shape of problem an explainable rules
engine solves.

TWO PARTS
  1. EQUITY SCREEN: per-stock verdict COMPLIANT / NON_COMPLIANT /
     PURIFICATION_REQUIRED — with the purification amount computed and
     shown, and every threshold cited.
  2. GROUNDED ANSWERS: customer questions are answered ONLY from rules in
     the registry. If no rule resolves the question, the agent says so and
     routes it to the Shariah board with the specific open question —
     it never improvises a ruling.

Run: python3 shariah_guard.py   (zero dependencies, Python 3.10+)
"""
from __future__ import annotations

from dataclasses import dataclass

# AAOIFI Shariah Standard No. 21 screening thresholds (the published rules)
MAX_IMPERMISSIBLE_INCOME = 0.05     # <5% of total revenue
MAX_DEBT_TO_MARKETCAP = 0.30        # interest-bearing debt <30% of market cap
MAX_INT_SECURITIES_TO_MC = 0.30     # interest-bearing securities <30% of market cap

PROHIBITED_SECTORS = {"conventional_banking", "alcohol", "gambling", "tobacco",
                      "pork", "adult_entertainment", "conventional_insurance"}


@dataclass
class Stock:
    ticker: str
    name: str
    sector: str
    revenue_impermissible_pct: float   # share of revenue from non-halal sources
    debt_to_marketcap: float
    int_securities_to_marketcap: float
    dividend_per_share_usd: float


@dataclass
class ScreenResult:
    stock: Stock
    verdict: str                # COMPLIANT | PURIFICATION_REQUIRED | NON_COMPLIANT
    reasons: list[str]
    purification_per_share_usd: float = 0.0


def screen(s: Stock) -> ScreenResult:
    reasons = []
    if s.sector in PROHIBITED_SECTORS:
        return ScreenResult(s, "NON_COMPLIANT",
                            [f"sector '{s.sector}' is prohibited outright (AAOIFI SS 21)"])

    if s.debt_to_marketcap >= MAX_DEBT_TO_MARKETCAP:
        reasons.append(f"interest-bearing debt {s.debt_to_marketcap:.0%} of market cap "
                       f"breaches the {MAX_DEBT_TO_MARKETCAP:.0%} cap (AAOIFI SS 21)")
    if s.int_securities_to_marketcap >= MAX_INT_SECURITIES_TO_MC:
        reasons.append(f"interest-bearing securities {s.int_securities_to_marketcap:.0%} "
                       f"of market cap breach the {MAX_INT_SECURITIES_TO_MC:.0%} cap (AAOIFI SS 21)")
    if s.revenue_impermissible_pct >= MAX_IMPERMISSIBLE_INCOME:
        reasons.append(f"impermissible income {s.revenue_impermissible_pct:.1%} of revenue "
                       f"breaches the {MAX_IMPERMISSIBLE_INCOME:.0%} cap (AAOIFI SS 21)")
    if reasons:
        return ScreenResult(s, "NON_COMPLIANT", reasons)

    if s.revenue_impermissible_pct > 0:
        # Compliant, but the impermissible slice of dividends must be purified.
        pur = s.dividend_per_share_usd * s.revenue_impermissible_pct
        return ScreenResult(
            s, "PURIFICATION_REQUIRED",
            [f"impermissible income {s.revenue_impermissible_pct:.1%} is under the 5% cap; "
             f"purify {s.revenue_impermissible_pct:.1%} of dividends (AAOIFI SS 21)"],
            purification_per_share_usd=round(pur, 4))
    return ScreenResult(s, "COMPLIANT", ["passes all AAOIFI SS 21 screens; no purification due"])


# ---------------------------------------------------------------------------
# Part 2 — grounded Q&A: answers come ONLY from this registry, or the agent
# routes to the Shariah board. It cannot improvise a ruling.
# ---------------------------------------------------------------------------
RULE_REGISTRY = {
    "equity_screening": "AAOIFI SS 21: impermissible income <5% of revenue; interest-bearing "
                        "debt and securities each <30% of market cap; prohibited sectors excluded.",
    "purification": "AAOIFI SS 21: the impermissible-income share of dividends must be donated "
                    "to charity; the platform computes and shows the amount per holding.",
    "murabaha_basics": "Murabaha: the bank must own the asset before selling it on at a "
                       "disclosed cost-plus markup; the markup is fixed at contract, not floating.",
}


def grounded_answer(question_topic: str) -> str:
    if question_topic in RULE_REGISTRY:
        return f"[cites registry:{question_topic}] {RULE_REGISTRY[question_topic]}"
    return (f"No rule in the registry resolves '{question_topic}'. Routing to the "
            f"Shariah board with this specific question — an answer will follow "
            f"their ruling. (The agent does not improvise rulings.)")


STOCKS = [
    Stock("AAPL", "Apple", "technology", 0.008, 0.18, 0.09, 1.00),
    Stock("MSFT", "Microsoft", "technology", 0.012, 0.11, 0.14, 3.00),
    Stock("JPM", "JPMorgan", "conventional_banking", 0.95, 0.60, 0.55, 4.60),
    Stock("BA", "Boeing", "aerospace", 0.002, 0.42, 0.05, 0.00),
    Stock("KO", "Coca-Cola", "beverages", 0.0, 0.24, 0.08, 1.94),
]

if __name__ == "__main__":
    print("=" * 78)
    print("Mal · Shariah Guard — every verdict cited, every open question routed")
    print("=" * 78)
    for s in STOCKS:
        r = screen(s)
        print(f"\n{s.ticker:<6} {s.name:<12} -> {r.verdict}")
        for reason in r.reasons:
            print(f"    - {reason}")
        if r.purification_per_share_usd:
            print(f"    purification due: USD {r.purification_per_share_usd:.4f} per share")

    print("\n" + "=" * 78)
    print("GROUNDED Q&A — the agent cites the registry or routes to the board")
    print("=" * 78)
    for topic in ("purification", "murabaha_basics", "crypto_staking"):
        print(f"\nQ: {topic}")
        print(f"A: {grounded_answer(topic)}")
