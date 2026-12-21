---
number: 458
status: Deferred
formerly:
- SOTA-tmp1rgz0
promote_when: A study with batch-clustered outcome labels compares a scorer trained on within-batch
  pairs against the same model trained on pooled per-item labels, evaluated by within-batch
  ranking on held-out batches, with intervals.
consensus: unassessed
consensus_note: Synthesized; no source tests it. Not assessed against the field.
title: When outcome labels are few and strongly clustered by batch, train and evaluate a text
  scorer on comparisons within a batch, not on per-item labels pooled across batches
version: 1
tags:
- analysis-and-evaluation
- training-optimization
date: '2026-11-28'
source:
- LIT-795
- LIT-859
---

<!-- pattern-ok-file: retired-citations LIT-859 — Deferred: filed in this contribution from its abstract; cited for what the abstract states, as the nearest established analogue -->
<!-- pattern-ok-file: retired-citations LIT-846 — Deferred; cited as related unread reading, not as support -->
<!-- pattern-ok-file: retired-citations LIT-847 — Deferred; cited as related unread reading, not as support -->

# SOTA-458: When outcome labels are few and strongly clustered by batch, train and evaluate a text scorer on comparisons within a batch, not on per-item labels pooled across batches

## Source

Gao, Schulman and Hilton (2022), [LIT-795](../literature.d/LIT-795.md); Joachims, Swaminathan and Schnabel (2016), [LIT-859](../literature.d/LIT-859.md).

## The practice

[LIT-795](../literature.d/LIT-795.md)'s proxies were trained on comparisons, and it found that below about 2,000 of them
every proxy was near chance and that repeating epochs did not substitute for more data. When
outcomes come in batches (sessions, campaigns, cohorts) whose base rates differ, a pooled
per-item label mixes "was this item good?" with "which batch was it in?". Comparing items
*within* a batch removes the batch's base rate, and a batch of n₁ positives and n₀ negatives
yields n₁·n₀ comparisons from n₁ + n₀ labels.

[LIT-859](../literature.d/LIT-859.md) is the nearest established analogue: implicit feedback is biased by where an item
was shown, and its propensity-weighted ranking objective learns from within-query comparisons
corrected for that bias rather than from raw per-item clicks.

- Train on within-batch pairs (Bradley–Terry or a ranking loss), never pairs across batches.
- Evaluate the same way: within-batch AUC on held-out batches, with batches as the bootstrap
  unit.

## Conditions

- Only when between-batch variance is a real share of the label's; with no batch effect,
  pooling loses nothing.
- Batches with one outcome class contribute no pairs.

## Why it is Deferred

Filed 2026-11-28 from the design work of luria-lora-feedback-steering (a project that labels Luria-record entries by whether later entries rest on them and steers drafting with a critic trained on that label). There, a fifth of the label's variance lay between filing sessions and a pooled
classifier would mostly learn which session an entry came from. Related unread notes:
[LIT-846](../literature.d/LIT-846.md) (positive-unlabeled learning) and [LIT-847](../literature.d/LIT-847.md) (delayed outcomes), both about labels whose
negatives are partly 'not yet observed'.
