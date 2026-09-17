# Masar (مسار) — *path*

**The critical path through Dubai's approval maze.**

| | |
|---|---|
| Sector | Construction / real estate development |
| Shape | Dependency graph + critical path |
| Buyer | Developer, or contractor running 6–10 concurrent projects |
| Status | Unvalidated concept |

## The problem

A building in Dubai doesn't get one permit. It gets a *sequence* of them, from
authorities that don't talk to each other: Dubai Municipality or Trakhees or DDA
or Dubai South depending on which square kilometre the plot sits on; DEWA for the
substation NOC and later energisation; Civil Defence for fire-and-life-safety
design approval, then site inspection, then final clearance; RTA if anything
touches a road; telecom infrastructure NOC; sewerage connection; then the
completion certificate that finally makes the asset rentable.

Each has its own portal, its own document set, its own cycle time, and — the part
that costs money — its own **prerequisites**. The failure mode isn't rejection on
merit. It's submitting for approval X before approval Y has landed, getting
bounced on a technicality, and going back into a multi-week queue.

The dependency map lives in the head of one senior planning engineer per firm,
who is also the bottleneck, and who eventually leaves.

## What it costs

Site overheads run whether or not work proceeds. Main contracts typically carry
liquidated damages per week of delay. And a finished tower waiting on energisation
is a fully-built asset earning nothing.

The asymmetry that makes this a product: **a delay is discovered weeks after the
mistake that caused it.** By the time the rejection email arrives, the sequencing
error is a month old.

## The product

A deterministic dependency graph per jurisdiction — not a document store. Encode,
per authority and per project type, what each submission *requires* to already
exist, and its realistic cycle time. Ingest live status. Compute the critical path
and **flag the submission you're about to make that will bounce**, before you make
it.

Agents draft cover letters and resubmission narratives; they never compute a date
or invent a reference number. A gate holds any draft citing a permit reference or
authority file number that doesn't exist.

## What would kill it

**There is no API.** Status comes from portals, PDFs and inboxes. If data entry
costs more than the delay it prevents, the product is dead. First version should
be email-ingest only, covering one authority pair deeply rather than all shallowly.

**The buyer may be the wrong one.** Project management consultants currently *bill*
for this coordination — selling them efficiency is selling them a revenue cut. The
developer paying for the delay is the better first customer.

## First test

Take one firm's last twelve months of submissions. Compute retrospectively how
many rejections were sequencing errors rather than technical ones. If it's under
15%, the thesis is wrong and you've spent a week finding out.
