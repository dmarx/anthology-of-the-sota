---
number: 464
status: Proposed
formerly:
- SOTA-tmp2dktx
promote_when: >-
  A second group training language models at three or more vocabulary
  sizes per budget, at two or more budgets, with the vocabulary changed at
  fixed tokenizer algorithm and corpus, more than one seed per arm, scored
  on held-out downstream tasks and not only on a tokenizer-adjusted loss,
  and finding the best vocabulary moves with compute. A refit of Tao et
  al.'s own runs, in either direction, does not count: those runs are the
  evidence already weighed here.
title: 'Grow the vocabulary with the compute budget, sub-linearly'
version: 1
tags:
- representation-and-encoding
- training-optimization
- model-architecture
date: '2026-12-09'
source:
- LIT-875
introduced_by:
- LIT-875
contested_by:
# Reanalyses Tao et al.'s fit: the pooled correlation it rests on vanishes
# within a model size, and the corrected refit moves the optimum.
- LIT-881
implementations: []
consensus: contested
consensus_note: >-
  One group's fits, single runs at 33M–1.13B non-vocabulary parameters,
  validated by three single-run pairs at 2.87B. A later reanalysis
  (LIT-881) finds the metric the fit depends on uninformative within a
  model size and, after a units correction, an optimum near 20K that ranks
  the predicted 35K below 32K; the refit has not been checked here. The direction
  (larger budgets want larger vocabularies) is not disputed; the numbers
  are.
summary: >-
  Tao et al. (2024), [LIT-875](../literature.d/LIT-875.md). Fit the compute-optimal vocabulary
  alongside the compute-optimal parameter count, and find it grows as about
  C^0.42 while non-vocabulary parameters grow as C^0.50. Predicted optima:
  about 40K for 3B non-vocabulary parameters, about 60K for 7B, over 200K
  for 70B. At 2.87B a 35K vocabulary beat 32K by 0.6 points at matched
  FLOPs, one run each. The constants are contested by [LIT-881](../literature.d/LIT-881.md).
---

<!-- inactive-ok-file: SOTA-293, SOTA-468, SOTA-469, SOTA-470, SOTA-tmphcpwb, SOTA-tmpr6pz9 — Proposed; cited as related work, its status noted where it bears -->
# SOTA-464: Grow the vocabulary with the compute budget, sub-linearly

## Source

- Tao et al. (2024), [LIT-875](../literature.d/LIT-875.md) — Scaling Laws with Vocabulary, Table 1
  and Tables 2–3. Read as [NOTE-430](../notes.d/NOTE-430.md).

## The practice

**Treat vocabulary size as a scaled hyperparameter, not a constant.** A
bigger model trained on more data can use more tokens, and the best size
grows more slowly than the rest of the model. Tao et al. fit three
estimates of the compute-optimal vocabulary and find vocabulary parameters
grow about as C^0.42 against C^0.50 for the non-vocabulary parameters.
Their Table 1 predictions, at compute-optimal data:

| Non-vocabulary parameters | Predicted optimal vocabulary |
|---|---|
| 3B | 37K–43K |
| 7B | 60K–67K |
| 13B | 81K–91K |
| 70B | 212K–231K |

The practical reading is the direction, not the third digit: a 32K
vocabulary is too small for a 70B model, and a 256K vocabulary is large
for a 2B one.

## The evidence

**The fit.** [LIT-875](../literature.d/LIT-875.md) trains models at six non-vocabulary sizes from
33M to 1.13B and ten vocabularies from 4,096 to 96,256 on one English
corpus, one run per configuration, with one learning rate at every size.
Many IsoFLOP points are interpolated rather than trained. Approach 3
extends Chinchilla's loss fit ([LIT-068](../literature.d/LIT-068.md)) by splitting the parameter term
into vocabulary and non-vocabulary parts.

**The validation** is three pairs at 2.87B non-vocabulary parameters,
FLOPs matched, single runs, seven-task zero-shot average:

| Budget | 32K | Predicted vocabulary |
|---|---|---|
| 2.8e20, undertrained | 43.2 | 43.9 (24K) |
| 1.2e21, compute-optimal | 47.9 | 48.5 (35K) |
| 2.3e21, overtrained | 50.3 | 51.6 (43K) |

Most per-task gaps are within the ±1–2 standard errors the paper prints.
The abstract's ARC-Challenge gain of 29.1 to 32.0 is the overtrained pair,
not the compute-optimal one the law is fitted for.

**The contest.** [LIT-881](../literature.d/LIT-881.md) reanalyses the fit from the paper's own
figure. The metric Tao et al. minimise, a unigram-normalised loss,
correlates with bits per character at r = 0.989 only when pooled across
model sizes. Within one size, where the points differ in vocabulary, r
runs from −0.61 to +0.48, and with each size's mean removed it is 0.057.
It also reports a units error in the fit (tokens per character evaluated
at V/1000) and a corrected refit with its optimum near 20K, below 32K
in each of 60 leave-one-out refits. The refit has not been checked here. It adds that
the law itself predicts a 32K-to-35K difference of 4.5e-5 nats per token,
against checkpoint-to-checkpoint scatter of about 0.009.

## Conditions

- **The parameter count includes one V × d matrix.** Tao et al. count the
  output projection and neither input table, so a tied and an untied model
  of the same V are scored alike ([SOTA-469](SOTA-469.md)). Report which convention
  is used ([SOTA-293](SOTA-293.md)).
- **Compute-optimal data.** With scarce data the best vocabulary at 302M
  fell from 16K to 10K, with excess data it rose to 24K, read from one
  heatmap. The paper still advises the compute-optimal vocabulary when
  overtraining.
- **Everything above 3B is extrapolated** from fits that stop at 1.13B.
- **Vocabulary is not compression.** A larger BPE vocabulary means more
  bytes per token. [LIT-879](../literature.d/LIT-879.md) finds an optimum near four bytes per token
  at fixed compute, and loses at every budget past it ([SOTA-470](SOTA-470.md)).
  Raising V past the point where compression passes that optimum is a
  different trade from the one fitted here.
- **Do not choose V by bits per byte either** ([SOTA-468](SOTA-468.md)).
- **Near 32K the choice is flat at small scale.** Across 32,768, 40,960 and
  49,152 tokens at 350M, with the construction method fixed and the
  vocabulary rebuilt for each size, each of 18 tokenizer variants moved by
  at most 2.1 points of downstream average, with no common direction
  ([LIT-tmpgowld](../literature.d/LIT-tmpgowld.md), §5.1 and Table 1: the default BPE 49.3, 49.4, 49.4; BPE
  with merge segmentation 49.0, 50.0, 48.1), single runs. That fits
  [LIT-881](../literature.d/LIT-881.md)'s point that the law itself predicts tiny differences there. It
  says nothing about how the optimum moves with compute.

[SOTA-tmphcpwb](SOTA-tmphcpwb.md) adds a narrower caution from a different kind of evidence: on a synthetic grammar, a larger input vocabulary helped a 2.4M model while a larger output vocabulary hurt it, so input-side gains are not evidence about the output side.

A vocabulary need not be fixed for the whole run: [SOTA-tmpr6pz9](SOTA-tmpr6pz9.md) files the one result, on a 10M model, for growing it during training, which says nothing about how the final size should move with compute.

## Known implementations

None in the record choose their vocabulary by this law.
