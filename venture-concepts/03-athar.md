# Athar (أثر) — *trace*

**The fine lands on the plate. The person who earned it is already gone.**

| | |
|---|---|
| Sector | Mobility / fleet operations |
| Shape | Temporal attribution + evidence bundle |
| Buyer | Car rental, leasing, delivery fleet, chauffeur services |
| Status | Unvalidated concept |

## The problem

A traffic fine in the UAE attaches to a vehicle, not a driver. For anyone running
a fleet where the vehicle changes hands, that single fact creates a recovery
problem with a clock on it.

The lag is what kills you. A fine can surface days or weeks after the event,
arriving through a different channel depending on which emirate issued it — each
with its own format and delay profile. By the time a rental company sees it, the
tourist who earned it has flown home, and the only leverage left is a card deposit
they will dispute, successfully, if the evidence bundle is thin.

For employee fleets the problem inverts but doesn't improve: you know who was
driving, but UAE labour rules constrain what may be deducted from wages and on what
basis, so an attribution you cannot *evidence* is one you cannot act on.

## The structural bit

This is a **temporal join with an honest third state**, and the third state is the
whole product.

Match `(plate, timestamp, location)` from the fine against `(plate, contract or
shift period, driver)` from the fleet system, and most fines resolve unambiguously.
But some land in a handover window — the hour between one renter dropping off and
the next collecting, a shift change, a vehicle at a depot with keys in a box. Those
are genuinely unattributable from the data.

Any system that resolves that ambiguity by guessing produces a clean-looking report
and an attribution that gets overturned. **The right behaviour is to refuse:** mark
it contested, name the ambiguity, let a human decide.

## The product

Ingest fines from every issuing channel. Join against contracts and shift records.
Produce, per fine, one of three outcomes: **attributed** with a complete evidence
bundle, **contested** with the specific ambiguity named, or **company liability**
where no driver can be established.

The evidence bundle is the deliverable — fine record, contract period, timestamped
handover condition report, GPS trace where available — assembled into something
that survives a chargeback or a labour hearing. Recovery rates are an evidence
problem, not a matching problem.

## What would kill it

**Unit economics.** If the average recoverable fine is small and baseline recovery
is already decent, the delta doesn't fund software. Unrecovered dirhams per vehicle
per month is the only number that matters, and it needs sizing from three firms,
not one.

**Data access.** Fine data comes from government portals built for humans. If
ingestion is fragile scraping, the product inherits that fragility permanently.

**Incumbency.** Rental management systems likely do naive plate-and-date matching
already. The wedge isn't the join — it's the disputes you win because the bundle is
complete, and the ones you correctly decline to chase.

## First test

One rental firm, twelve months of fines and contracts. What fraction went
unrecovered, and of those, how many fell in an *unambiguous* contract window? That
second number is the entire addressable value.
