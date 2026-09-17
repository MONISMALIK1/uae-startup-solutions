# UAE Startup Solutions — researched problems, working engines

Eleven UAE/GCC companies researched; for each, the *real* problem was
diagnosed from primary evidence (their own review pages, policy documents,
and regulator rules — never assumed), then solved with a small, explainable,
zero-dependency Python engine.

Five solutions grew into full standalone repositories; seven live here as
compact working prototypes, alongside [fifteen venture concepts](venture-concepts/)
examined from first principles. All follow the same house pattern:

- **Explainable by construction** — every decision carries its reasons; the
  rules are published UAE regulations or the company's own policy, cited.
- **Structural vs fixable** — decisions distinguish "here is the lever that
  fixes it" from "no lever fixes this," because those need different actions.
- **Grounded, never improvised** — agents may only cite facts on the record
  or rules in a registry; when nothing resolves the question, they say so.
- **Everything gets a date** — holds, reviews, and claims carry computed
  SLAs; the undated "we're working on it" is not an emittable output.

## Full standalone builds

| Company | Problem (evidenced) | Solution | Repo |
|---|---|---|---|
| Klaim (Abu Dhabi, healthcare fintech) | UAE insurers run AI claim validation; ~80% of provider revenue stuck in pending/denied claims | Pre-submission denial-risk scorer on DHA-style rejection codes + grounded appeal agent | [klaim-denial-shield](https://github.com/MONISMALIK1/klaim-denial-shield) |
| Ziina (Dubai, licensed payments) | AED 27,990 frozen over a single AED 865 dispute — a 32x hold, undated | Bounded-hold engine: hold the computed exposure, date every hold, AML-safe messaging | [ziina-fairhold](https://github.com/MONISMALIK1/ziina-fairhold) |
| Mamo (Dubai, DFSA payments) | Funds frozen up to 540 days with no evidence or release date | Stress-tested reserve engine with bounded holds and a regulator audit log | [mamo-fairhold](https://github.com/MONISMALIK1/mamo-fairhold) |
| Alaan (Dubai, spend management) | AI expense agents need FTA-defensible decisions to earn auto-post trust | Seven UAE-FTA-grounded checks; computes safely-reclaimable vs blocked VAT | [alaan-expense-agent](https://github.com/MONISMALIK1/alaan-expense-agent) |
| Keyper (Dubai, proptech fintech) | Rent-now-pay-monthly carries tenant default risk on 12-instalment plans | Explainable underwriting score with deposit-priced mitigation and structural caps | [keyper-tenant-risk](https://github.com/MONISMALIK1/keyper-tenant-risk) |

## Compact prototypes (this repository)

| Folder | Company | Problem (evidenced) | Engine |
|---|---|---|---|
| [stake-fair-exit](stake-fair-exit/) | Stake (Dubai, fractional real estate) | Exits forced 5-20% below value; thin order book has no trusted price | Fair-value band + match-probability pricing + expected-time-to-exit disclosure |
| [huspy-bank-fit](huspy-bank-fit/) | Huspy (Dubai, mortgages) | "Rejected without any explanation" — files sent to banks they could never pass | CBUAE hard rules + per-bank overlays, run *before* submission; names the fixing lever |
| [bayzat-claims-agent](bayzat-claims-agent/) | Bayzat (Dubai, HR + insurance) | "Not even a proper follow up with the insurance" — claims vanish into silence | Grounded status answers, computed SLAs, auto-chase on insurer breach |
| [sarwa-withdrawal-clarity](sarwa-withdrawal-clarity/) | Sarwa (Abu Dhabi, robo-advisor) | Withdrawal safeguards discovered as silent failures; wires arriving short | Pre-submission safeguard check, net-amount preview, dated ETA on every state |
| [mal-shariah-guard](mal-shariah-guard/) | Mal (Abu Dhabi, AI-native Islamic bank) | An AI bank where one hallucinated Shariah ruling ends the trust story | AAOIFI numeric screening with computed purification + registry-grounded Q&A that routes open questions to the board |
| [flow48-clear-decline](flow48-clear-decline/) | Flow48 (Dubai, SME revenue-based financing) | 24-48h decisioning at Series-A scale produces fast, unexplained declines — fixable ones churn forever | Named-reason eligibility rules, three-way verdict with the cheapest lever quantified (incl. counter-offers), and a computed re-activation date that turns the decline pile into a pipeline |
| [tawazun-care-triage](tawazun-care-triage/) | *venture concept — no named company* | UAE adult diabetes prevalence is 20.7% (IDF); basic plans from ~AED 320/yr leave ~AED 30-60/member/yr for chronic care, against a model clinically proven to need 11+ contacts per 90 days | Deterministic triage that spends a hard coaching budget on the highest-value members, escalates clinically *outside* that budget, and reports every member it could not fund |

## Venture concepts

Fifteen UAE operational problems examined from first principles — a different
artifact from the engines above, which each solve a researched problem at a
*named company*. These are **unvalidated arguments**, each carried far enough
to find the thing that would kill it, and each ending in a first test that
costs about a week and a spreadsheet rather than a funding round.

**→ [venture-concepts/](venture-concepts/)** — index, and two patterns that
recurred independently across unrelated sectors.

One of the fifteen has real desk research behind it:
[Tawazun](venture-concepts/15-tawazun.md), whose
[market analysis](research/tawazun-market-analysis.md) killed the original
thesis — a funded incumbent with published clinical outcomes already occupies
it — and produced a narrower, better-positioned one. The engine above is what
survived.

## Run any prototype

```bash
cd <folder>
python3 <file>.py     # zero dependencies, Python 3.10+
```

Each file's docstring carries the researched problem, the fix, and the
design reasoning.

## Honest limitations

All sample data is synthetic and thresholds are illustrative — each engine
documents what production calibration would need. These are deliberately
transparent rules layers: the published-rules domains they target (CBUAE
caps, AAOIFI screens, insurer SLAs, FTA VAT rules) are exactly where an
explainable engine is the right first version, and each one labels the data
a learned model would later train on.

## Contact

Monis Malik — malikk.monis@gmail.com — Dubai, UAE
