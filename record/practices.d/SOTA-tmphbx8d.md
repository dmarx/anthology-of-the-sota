---
status: Deferred
promote_when: >-
  The same drafter, on the same target and data, run with a full-vocabulary
  output layer and with a clustered one, reporting acceptance length,
  drafting time per token and end-to-end tokens per second, with the
  number of clusters and the number kept per step stated. What would not
  satisfy it: a model report saying acceptance was "similar" without a
  number, or a speedup for the clustered drafter against plain decoding,
  which does not isolate the output layer.
consensus: unassessed
consensus_note: >-
  One lab ships it (Gemma 4's E2B and E4B drafters, LIT-864) with one
  unquantified sentence about acceptance. Shrinking a drafter's output
  layer by other means, such as drafting over a frequency-ranked subset of
  the vocabulary, exists outside the record; none of it has been read
  here, so the field has not been judged.
title: "When a small drafter serves a large vocabulary, score token clusters and take the top few rather than projecting onto every token"
version: 1
tags:
- inference-optimization
- model-architecture
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-864 (Gemma 4) is the statement and the only instance in the record:
# a d × 262,000 projection replaced by d × 4,096 cluster scores in the E2B
# and E4B drafters, at "a similar acceptance rate", unquantified.
- LIT-864
# First statement for drafters in the record. Class-factored output layers
# for language models are far older (class-based softmax), and shrinking a
# drafter's output vocabulary by frequency is older than Gemma 4; neither
# is filed, and no earlier document proposing clusters for a drafter
# specifically is known here.
introduced_by:
- LIT-864
extends:
- SOTA-227
implementations: []
summary: >-
  Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md). With a 262k-token vocabulary, the output
  projection of a drafter only 256 wide is larger than the rest of the
  drafter. Gemma 4's on-device drafters replace it with scores over 4,096
  clusters of tokens and a top-k over those, cutting the final matmul 64×,
  "while preserving a similar acceptance rate". No number is given for the
  acceptance, the speedup or the cost. Deferred: the arithmetic is sound
  and the outcome is unmeasured.
---
<!-- inactive-ok-file: SOTA-tmpkjk9x, SOTA-tmpo8yhr — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmphbx8d: When a small drafter serves a large vocabulary, score token clusters and take the top few rather than projecting onto every token

## What to do

When the drafter for [SOTA-227](SOTA-227.md)'s accept-reject decoding is narrow and the
target's vocabulary is large:

1. Partition the vocabulary into clusters (Gemma 4's E2B and E4B drafters
   use 4,096).
2. At each drafting step, project the drafter's state onto the cluster
   scores instead of onto every token, and take the top-k clusters.
3. Draft from the tokens inside the clusters kept.

Then verify as [SOTA-227](SOTA-227.md) says. The guarantee requires each drafted token to
be a sample from the `q` used in the ratio, so `q` has to be the
distribution the clustered layer actually samples from, which is zero
outside the kept clusters. At temperature 0 this does not arise.

## Why

**The output layer is the drafter's largest cost.** [SOTA-227](SOTA-227.md)'s speedup
depends on the drafter's cost `c` per drafted token, and a drafter that is
small in its layers is not small in its output projection when the
vocabulary is large. Gemma 4's vocabulary has 262k entries and its E2B and
E4B drafters are four Transformer layers of width 256 ([LIT-864](../literature.d/LIT-864.md), §2.6). The
report says only that the final matrix multiplication goes "from d ×
262,000 to d × 4096", a factor of 64, without saying which width `d` is. At
the drafter's own width, by the record's arithmetic, the full projection
would hold about 67M weights against about 3M for four layers of width 256
(assuming the usual fourfold MLP), so it would be some twenty times the rest
of the drafter; the clustered layer is about 1M. At batch 1, where decoding
is bound by reading weights, that ratio is roughly the ratio of time.

**That is the entire case, and the outcome is one sentence.** The report
says the change keeps "a similar acceptance rate" ([LIT-864](../literature.d/LIT-864.md), §2.6) and gives
no acceptance rate, draft length or speedup for any drafter, clustered or
not ([NOTE-427](../notes.d/NOTE-427.md), C5 and C6). How the clusters are formed, what k is, and
whether the larger models' drafters use the full projection, is not said.

## Conditions

**Deferred, and why.** The cost argument is arithmetic and holds; the
claim that acceptance survives is unmeasured. A clustered layer cannot
propose a token outside its top clusters, so the loss of acceptance should
grow where the target's next token is unpredictable. Nothing here says
how much.

**It matters only where the vocabulary dwarfs the drafter.** Gemma 4 uses
it for the 256-wide drafters of its on-device models, and not (as far as
the report says) for the 1,024-wide drafters of the 26B and 31B models. A
drafter that shares the target's frozen output head, as EAGLE's
([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)) and DFlash's ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) do, pays the
full projection at the target's width,
which is where this saving would be largest; no paper in the record tries
it there. That shared frozen head is filed as [SOTA-tmpkjk9x](SOTA-tmpkjk9x.md), Deferred because no paper ablates it either.

**Exactness under sampling needs the honest `q`.** A drafter that scores
clusters and then picks tokens within them by a rule other than sampling
is exact only at temperature 0, as [SOTA-227](SOTA-227.md) says of any search-chosen
draft.

## Source

Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4, the design and its one sentence.

## Known implementations

- Gemma 4 E2B and E4B drafters. Adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)).
