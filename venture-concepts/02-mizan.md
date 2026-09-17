# Mizan (ميزان) — *the scales*

**The district cooling bill nobody can check.**

| | |
|---|---|
| Sector | Utilities / property management |
| Shape | Entitlement verification |
| Buyer | Owners' association, property manager |
| Status | Unvalidated concept |

## The problem

A large share of UAE cooling demand runs through district cooling plants —
Empower, Tabreed, Emicool — piping chilled water to towers instead of each unit
having its own condenser. It produces a bill with a structure most tenants have
never encountered.

Two parts. **Consumption** — what you used. And **capacity** — a fixed annual
charge based on the refrigeration tons *allocated* to your unit, billed whether or
not you were in the country that month. An empty apartment still pays it.

Here is the part that makes it a product: **the allocated RT figure is set once,
at design or handover, from the developer's drawings — and then never revisited.**
A unit drawn as open-plan retail and fitted out as a storage room carries the
retail allocation forever. A floor that was subdivided keeps its pre-subdivision
numbers. Nobody re-measures.

## What it costs

The capacity charge is invisible and permanent. A unit over-allocated by a few
tons overpays every month for the life of the lease, and the error compounds across
a portfolio — an owners' association with a few hundred units carries the same
defect a few hundred times.

The asymmetry: **a consumption error shows up as a weird month and gets queried.
A capacity error shows up as a slightly-too-high normal, forever, and never does.**

## The product

Not a bill scanner — an **entitlement checker**. Reconcile the allocated RT per
unit against what the unit's actual consumption profile implies it needs, across a
full cooling season. Sustained consumption far below allocated capacity is the
signature of a stale allocation, and the arithmetic to demonstrate it is
deterministic.

Then package the finding for the regulator's dispute process: the allocation on
record, the consumption series, the tariff applied, the delta. Agents draft the
dispute narrative; they never produce a reading or a tariff figure.

## What would kill it

**The recurring-revenue story is weak.** An allocation audit is largely one-time
per unit. Continuous re-checking as fit-outs change, monthly tariff validation, and
portfolio onboarding are the candidate answers — but if none are worth a
subscription, this is a consultancy with a tool. A fine business; a different one.

**Data access.** You need per-unit consumption history, which sits with the cooling
provider or the building's BMS. If the only path to it runs through the provider
you are about to dispute with, the product has a structural problem.

## First test

One building, two years of per-unit consumption data. Compute implied peak demand
per unit against allocated RT. If fewer than 10% of units are materially
over-allocated, the thesis is wrong.
