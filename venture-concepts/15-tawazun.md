# Tawazun (توازن) — *balance*

**The UAE has one of the highest rates of diabetes on Earth, mandatory health insurance, and almost no one being paid to prevent the expensive part.**

| | |
|---|---|
| Sector | Healthcare / chronic disease management |
| Shape | Outcome-priced care + triage engine |
| Buyer | Health insurer writing basic-plan business |
| Status | **Researched** — see [market analysis](../research/tawazun-market-analysis.md) and [working engine](../tawazun-care-triage/) |

> This is the most developed concept in the set. The original thesis turned out to be
> **substantially occupied by a funded incumbent**, and the repositioning below is what
> survived that research. Read the [market analysis](../research/tawazun-market-analysis.md)
> first — it is the more useful document.

## The problem

Diabetes prevalence in the UAE is **20.7% of adults** ([IDF](https://idf.org/our-network/regions-and-members/middle-east-and-north-africa/members/united-arab-emirates/)),
against an adult population of roughly 7.7 million — on the order of **1.6 million
diabetics**.

Diabetes is cheap until it isn't. A controlled patient costs consultations, medication and
labs. An uncontrolled one, years later, costs retinopathy, nephropathy and dialysis,
cardiovascular events, neuropathy and amputation. UAE cost data puts the multiplier at
**2.2× with microvascular complications, 6.4× with macrovascular, and 9.4× with both**
([PMC2988742](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2988742/)).

What determines which curve a patient ends up on is mostly not medical knowledge. It's
adherence, diet, movement and follow-up — daily behaviour sustained for decades by a
person who feels fine. The clinical system sees that person for fifteen minutes every few
months.

## Why the obvious product doesn't work

The obvious product is an app, and their common failure is engagement decay. What moves
outcomes is **structured human contact** — a coach who knows the patient, contacts them
proactively, and escalates when the data says to.

This is empirically settled in this exact market. GluCare.Health's published data shows
HbA1c reductions of **−1.7% to −2.38% at 90 days**, with interaction count independently
predicting improvement after adjusting for age, BMI, medication and baseline control
([PubMed 41356012](https://pubmed.ncbi.nlm.nih.gov/41356012/)).

**They also already do outcome-based pricing.** Which is why the original thesis is dead
and the repositioned one matters.

## The repositioned thesis

GluCare proved the clinical model and won the premium segment — a clinic-anchored,
interaction-intensive product requiring 11+ contacts per 90 days. Nobody has made it work
at **basic-plan economics**.

Mandatory health insurance extended UAE-wide on 1 January 2025, reaching private-sector
and domestic workers across the Northern Emirates, with basic packages from around
**AED 320 per year**, a AED 150,000 cap, and chronic conditions covered with no waiting
period.

At AED 320 of annual premium, a realistic programme budget is perhaps **AED 30–60 per
member per year**. One premium-clinic consultation exceeds a member's entire annual
premium. So you cannot buy the outcome with human contact.

**That reframes the engineering problem precisely:**

> Interactions drive outcomes. If you can afford two per quarter instead of eleven, the
> entire product is deciding *which two, for whom, and when.*

That is a deterministic triage engine over claims, pharmacy refill gaps, labs and device
data — computing who is drifting and who is about to decompensate — with agents drafting
outreach and a gate holding any message asserting a clinical fact the record doesn't
support.

**A working version of that engine is in [`tawazun-care-triage/`](../tawazun-care-triage/).**

## What would kill it

**The AED 150,000 cap cuts both ways.** It means the insurer fully bears DKA admissions
(UAE average **~$12,274**, 10.2-day stay — [PubMed 41175315](https://pubmed.ncbi.nlm.nih.gov/41175315/)),
which is good for the pitch. It also means catastrophic long-horizon costs breach the cap
and land elsewhere, weakening the incentive to prevent those. Sell on admissions inside
the cap, not twenty-year complication avoidance.

**Effect size will not transfer.** GluCare's results came from engaged, affluent,
self-selected patients. This population differs in literacy, language, shift work, housing
and food environment. **Assume a materially smaller effect and measure it on your own
cohort before signing any risk deal.**

**Margin-thin insurers may not buy at all.** At AED 320 premiums, the cheapest chronic-care
programme is none.

## First test

One question to two or three insurers writing Northern Emirates basic-plan business:
**what is your annual claims cost per diabetic member, and what would you pay per member
per year for a programme that reduced admissions?**

If the answer is a number, it sizes the company. If it's "nothing, we priced the risk in,"
this is dead — in a week.
