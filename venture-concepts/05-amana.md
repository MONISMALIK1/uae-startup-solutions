# Amana (أمانة) — *the thing held in trust*

**A cold chain break at 48°C is not the same event as a cold chain break at 12°C.**

| | |
|---|---|
| Sector | Food logistics / import |
| Shape | Continuous physical sensing + attribution |
| Buyer | Supplier, or retailer who mandates it |
| Status | Unvalidated concept |

## The problem

The UAE imports the overwhelming majority of its food. Every chilled and frozen
item passes through a chain — vessel, port, customs hold, cross-dock, distribution
centre, store back-of-house, shelf — and each handover is a moment where the
temperature can leave its band with nobody watching.

The physics is the UAE-specific part. A reefer whose doors sit open for thirty
minutes in Rotterdam is an incident. The same thirty minutes on a Jebel Ali apron in
July, at ambient above 45°C, is a materially different thermal event: product core
temperature rises far faster, shelf life is consumed faster, and the degradation
shows up not as spoiled goods at delivery but as **produce that dies three days
early on a retail shelf** — long after everyone has signed for it.

That delay is the commercial problem. The loss surfaces at the retailer; the cause
occurred upstream at a handover nobody instrumented. The dispute is then settled by
commercial leverage, which means the party with less of it eats the loss regardless
of who caused it.

## The structural bit

This is attribution, like [Athar](03-athar.md) — but the evidence is **continuous
and physical** rather than discrete and documentary, which changes what proof means.

With a fine, there's a timestamp and either a contract covers it or it doesn't.
With a cold chain, the question is: *between which two handovers did the excursion
occur, and was it severe enough to matter?* Severity isn't binary — it is
time-above-threshold integrated against product sensitivity. Two hours at 6°C and
twenty minutes at 18°C are different events with different shelf-life consequences,
and collapsing both into "an excursion" throws away the information that settles the
dispute.

An excursion that straddles a handover is **genuinely unattributable**, and saying
so is worth more than picking a party.

## What would kill it — and it's the whole idea

**The sensor is not the product.** Cold chain data loggers already exist and are
good. If the pitch is "we put a tag in the box," this is a hardware company entering
a market with established players and hardware margins.

The only defensible wedge is the **dispute layer specific to this corridor**: the
actual handover topology of UAE import logistics, the specific ambient extremes, and
an evidence bundle both parties accept as settling a claim. That is a commercial and
standards problem wearing a technology costume, and it may need a retailer to mandate
it rather than a startup to sell it.

**Who pays?** The retailer has the leverage and doesn't bear the loss. The supplier
bears the loss and has no leverage to impose instrumentation. Products where payer
and beneficiary differ tend to die quietly.

## First test

Don't build anything. Get one supplier's twelve months of retailer claims and ask:
**what fraction were disputed on cause rather than on fact?** If suppliers mostly
concede because the product clearly failed, better evidence changes nothing.
