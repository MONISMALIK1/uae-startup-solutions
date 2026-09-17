# Tawazun — care triage

**Deciding which two phone calls to make, when you can only afford two.**

```bash
python3 care_triage.py     # zero dependencies, Python 3.10+
```

## The researched problem

UAE adult diabetes prevalence is **20.7%** ([IDF](https://idf.org/our-network/regions-and-members/middle-east-and-north-africa/members/united-arab-emirates/))
— roughly **1.6 million diabetic adults**. Mandatory health insurance extended UAE-wide
on 1 January 2025, reaching private-sector and domestic workers across the Northern
Emirates with basic packages from **~AED 320/year**, an AED 150,000 cap, and chronic
conditions covered with no waiting period.

The clinical question is settled in this exact market. GluCare.Health's published data
shows HbA1c reductions of **−1.7% to −2.38% at 90 days**, with *interaction count*
independently predicting improvement after adjusting for age, BMI, medication and
baseline control ([PubMed 41356012](https://pubmed.ncbi.nlm.nih.gov/41356012/)).

**More human contact produces better control.** That is not in dispute.

## The constraint that makes this a different product

Those results came from **11+ interactions per 90 days**, in a premium clinic, with
affluent self-selected patients. At AED 320 of annual premium, a realistic programme
budget is **AED 30–60 per member per year**. One premium consultation exceeds a
member's entire annual premium.

So you cannot buy the outcome with human contact.

> If you can afford two interactions per quarter instead of eleven, the entire product
> is deciding **which two, for whom, and when.**

This engine is that decision, made deterministically and explainably.

Full market analysis, including why the original thesis was abandoned:
[`../research/tawazun-market-analysis.md`](../research/tawazun-market-analysis.md)

## What it emits

Four dispositions, each carrying named reasons and a computed contact-by date:

| Disposition | Meaning |
|---|---|
| `CLINICAL_ESCALATION` | A coach call cannot fix this — it needs a clinician |
| `OUTREACH` | A coach call can plausibly fix this; the lever is named |
| `DEFERRED` | Scored for outreach, capacity exhausted — **never silently dropped** |
| `MONITOR` | No action indicated this cycle, and why |
| `INSUFFICIENT_DATA` | The record cannot support a decision; says so |

## Design decisions worth arguing with

**Structural vs fixable.** A 40-day refill gap has a lever: call them. DKA-range
hyperglycaemia does not — routing that member to a health coach wastes the contact and
delays care. Different problems, different dispositions.

**Clinical escalations never consume coaching capacity.** A capacity limit is a
commercial constraint and must not become a clinical one. Escalations bypass the budget
entirely.

**Deferred is a first-class output.** An unfunded high-risk member is the single most
important line on a payer's report — it is precisely the number that sizes the
programme. Dropping it would make the report look better and the business worse.

**Insufficient data is a real answer.** A member with no HbA1c and no claims history is
not low-risk. They are unknown, and the engine says so rather than scoring them healthy.

**Every threshold is published in the source file** and calibratable. They are
illustrative defaults — production calibration would fit them to the payer's own cohort
and admission history.

## Honest limitations

- **Sample data is synthetic.** Thresholds are illustrative, **not clinical guidance**.
- **Effect size will not transfer.** GluCare's −2.38% came from engaged, affluent,
  self-selected patients. This population differs in literacy, language, shift work,
  housing and food environment. Assume materially smaller, and measure on your own
  cohort before signing any risk deal.
- **This engine ranks; it does not treat.** Every disposition routes to a human.
- The scoring weights are a starting hypothesis. The data a learned model would later
  train on is exactly what this engine logs: disposition, reasons, and what happened next.
