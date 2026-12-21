---
number: 468
status: Skimmed
formerly:
- NOTE-tmp7pduk
paper: 'LIT-152'
title: 'On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability'
version: 1
date: '2026-12-10'
summary: >-
  A partial reading of §2.3 (n-gram embedding) only, made to check one
  sentence. The report reads its n-gram table through Engram's contextual
  gate without ablating the gate, and tried Engram's token normalization
  among other parameter-efficiency strategies with "no consistent
  performance gains", printing no numbers and naming no metric.
---
<!-- pattern-ok-file: retired-citations SOTA-326, SOTA-512, SOTA-557 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-468: On the Design of Qwen3.8-Next Architecture: Evaluation, Efficiency, and Training Stability

Skimmed, narrowly, from the arXiv PDF as extracted text, on 2026-12-10,
while filing practices from Engram ([LIT-869](../literature.d/LIT-869.md)). What was read: the opening
of §2.3 (motivation and set-up), §2.3.1's text on placement, and the
closing paragraph of §2.3.2 on parameter-efficiency strategies, plus one
sentence of §3.1 on the table's optimizer. Tables 7–9 were not read in
this pass; their numbers in the record come from the earlier filing
recorded in [LIT-152](../literature.d/LIT-152.md)'s entry and in [SOTA-326](../practices.d/SOTA-326.md), not from this pass. Nothing else in the paper
(token mixing, the gated residual, training stability) was read here.

## Contribution

Not assessed from this reading. For §2.3 only: an ablation of an n-gram
embedding layer's placement, of the trade against experts and of table
size, in a Gated DeltaNet hybrid MoE at 300 tokens per active parameter.

## Key insight

Not read closely enough to state.

## Assumptions

- §2.3 uses multi-head hashing for lookup ("Roy et al., 2022; Huang et
  al., 2025") and injects the embeddings "into residual stream through
  contextual gating mechanism (Cheng et al., 2026)", that is, Engram's
  gate. The gate is a fixed design choice, never ablated
- 300 tokens per active parameter throughout §2.3

## Key results

- **Placement** (§2.3.1, text): single layers at 1–4, 10, 15 and 25, and
  layer 2 combined with 15 or 25, at a fixed table budget. "No single
  depth regime consistently dominates"; splitting the budget "yields no
  consistent benefit"; "A single N-gram embedding layer is sufficient".
  The placement ranking was similar under full attention and Gated
  DeltaNet. Layer 2 is chosen so host-memory prefetch overlaps layer 1
- **Parameter-efficiency strategies** (end of §2.3.2): "token
  normalization for vocabulary compression (Cheng et al., 2026),
  non-uniform allocation across N-gram orders, and frequency-based
  partitioning of embedding slots" were explored, and "we observed no
  consistent performance gains in our training recipe". No table, no
  numbers, and no statement of whether loss or benchmarks were measured
- **Optimizer** (§3.1, one sentence): "the n-gram embedding table runs on
  Adam with weight decay disabled"

## Claims

Not filled: this is a `Skimmed` note.

## Method

Not read beyond the set-up sentences above.

## Concepts

- **N-gram embedding layer** — short n-grams ending at each token serve as
  keys into embedding tables, and the retrieved vectors augment that
  token's representation (§2.3)

## Connections

§2.3 cites OverEncoding ([LIT-872](../literature.d/LIT-872.md)), N-Grammer and Engram ([LIT-869](../literature.d/LIT-869.md)) for
n-gram memory, and Engram for both the gate and the token normalization.

## Recommendations

None drawn from this reading.

## Bearing on the record

- **[SOTA-512](../practices.d/SOTA-512.md)** (normalize token ids before forming n-gram keys):
  the normalization sentence above is the contesting evidence, held as
  `contested_by`. It is a statement without numbers, so the contest is
  between a single-run loss ablation and an unquantified null.
- **[SOTA-557](../practices.d/SOTA-557.md)** (gate the n-gram read with the hidden state): the
  report's use of the gate is adoption, not a second measurement ([DP-005](../../docs/design-principles.md#dp-5)).
- **[SOTA-326](../practices.d/SOTA-326.md)**: the placement text agrees with what [SOTA-326](../practices.d/SOTA-326.md) already
  quotes from this paper.

## Limitations

Of the paper, as far as read: the normalization null has no numbers or
metric. Of this note: Tables 7–9 and everything outside §2.3 and one
sentence of §3.1 were not read in this pass.

## Open questions

- What did the token-normalization run measure, at what size, and by how
  much did it differ from the baseline? A full reading of §2.3 and any
  appendix should say whether a number exists.
- Was the gate ever run without, inside this recipe?
