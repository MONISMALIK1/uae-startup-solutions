# Flow48 Clear Decline

An explainable eligibility engine for revenue-based financing (RBF) where
every non-approval leaves with a named reason, the cheapest lever to fix it,
and a computed re-activation date — so declined SMEs re-enter the funnel as
a scheduled pipeline instead of churning.

## The problem (evidenced)

[Flow48](https://www.flow48.com/) (Dubai, founded 2022, USD 69M Series A in
February 2025) advances capital to SMEs against future revenue, with
decisions in 24-48 hours. Its published floor: at least one year of trading
history and roughly USD 100K annual revenue. Fast decisioning at Series-A
scale, across the UAE, South Africa, and now Saudi Arabia, produces a
growing pile of fast, unexplained declines.

The waste is that many declines are fixable:

- trading history two months short of the floor,
- one customer a few points over a concentration cap,
- a requested amount just past the affordability line,
- a revenue run-rate that crosses the floor next quarter at current growth.

An SME told only "no" churns forever, and the acquisition cost that brought
it is burned. An SME told *which* condition failed, *what* fixes it
cheapest, and *when* it will next qualify is a scheduled re-application.

## The design

Deterministic rules, each firing with a named reason — never a bare score.

| Rule | Threshold | On failure |
|---|---|---|
| Excluded sector | crypto, gambling, weapons | structural — honest no |
| Sustained revenue decline | last-3-month avg < 70% of opening quarter | structural — honest no |
| Trading history | ≥ 12 months | lever: the exact calendar date history reaches the floor |
| Revenue floor | ≥ AED 367,000 annualized (~USD 100K) | lever: months until current growth crosses the floor, or a target run-rate if flat |
| Revenue volatility | coefficient of variation ≤ 0.35 | lever: three consecutive stable months |
| Customer concentration | top customer ≤ 40% of revenue | lever: AED/month of other-customer revenue that dilutes the top account below the cap |
| Payment load | (existing debt service + new repayment) ≤ 30% of avg monthly revenue | lever: a **counter-offer** — the largest amount fundable today, computed and rounded |

Three verdicts:

- **ELIGIBLE** — fund at the requested amount.
- **CONDITIONS** — only fixable failures. All levers are listed, sorted by
  time-to-ready; the cheapest is what the SME is told to act on first. Where
  affordability binds, the engine converts the decline into a counter-offer
  fundable today.
- **INELIGIBLE** — a structural reason no lever fixes. Saying this honestly
  is a feature: false hope wastes both sides' time.

Every CONDITIONS decision carries a **re-activation date**: the first date
all failed conditions can simultaneously be true (max over levers). The
portfolio view groups these by month — the decline pile priced as a
pipeline, which is the number a growth team actually wants.

## Run it

```bash
python3 clear_decline.py    # zero dependencies, Python 3.10+
```

Sample output (run date pinned to 2026-07-16 for reproducibility):

```
[CONDITIONS] Lulwa Beauty — requested AED 100,000 / 12mo
  - annualized revenue AED 319,000, floor AED 367,000
  - payment load 36% of monthly revenue, cap 30%
  cheapest lever: counter-offer: AED 80,000 over 12mo is fundable today
  also needed:    current growth (+6.5%/mo) crosses the floor in ~1mo
  >> counter-offer available today: AED 80,000
  re-activation: 2026-08-15 (auto re-check scheduled)

PORTFOLIO: the decline pile as a pipeline
  applications: 8  |  eligible now: 1  |  conditional: 5  |  structural: 2
  recoverable share of non-approvals: 71%
  2026-07: 2 file(s) re-enter — Sahab Logistics, Falak Facilities
  2026-08: 1 file(s) re-enter — Lulwa Beauty
  2026-10: 2 file(s) re-enter — Dune Cafe Group, Retail Basket LLC
```

## Honest limitations

- All applicant data is synthetic; thresholds beyond Flow48's two published
  floors (12 months trading, ~USD 100K revenue) are illustrative and would
  be calibrated to the lender's actual loss data.
- The repayment model is a flat-fee approximation; production RBF sweeps a
  revenue percentage, which makes the affordability solve a distribution,
  not a point estimate.
- Growth extrapolation for the revenue-floor crossing is a naive
  compound-rate fit; a production version would use a seasonally adjusted
  forecast with a confidence band and date the re-check to the band's
  conservative edge.
- The engine is the transparent rules layer a learned model would later sit
  behind: the rules generate the labelled outcomes (re-activation
  conversions) that make training a ranking model worthwhile.
