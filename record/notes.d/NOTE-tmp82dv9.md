---
status: Skimmed
paper: 'LIT-158'
title: 'A Distributed Data-Parallel PyTorch Implementation of the Distributed Shampoo Optimizer for Training Neural Networks At-Scale'
version: 1
date: '2026-12-10'
summary: >-
  A partial reading for two knobs. On ImageNet ResNet-50 with Shampoo grafted
  from SGD, recomputing the preconditioner every 1, 20, 50 or 100 steps
  leaves 90-epoch validation accuracy within 0.06 points (77.48 to 77.44)
  while overhead falls from 53% to 2% (Table 4); and blocking large
  dimensions at 1,024 to 8,192 moves accuracy by about 0.2 points (Table 5).
  Run counts for those two tables are not stated.
---
<!-- inactive-ok-file: SOTA-tmpp1kra, SOTA-tmpu3f4z — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmp82dv9: A Distributed Data-Parallel PyTorch Implementation of the Distributed Shampoo Optimizer for Training Neural Networks At-Scale

Skimmed on 2026-12-10, from the arXiv v1 PDF as extracted text, while
filing [SOTA-tmpu3f4z](../practices.d/SOTA-tmpu3f4z.md) and [SOTA-tmpp1kra](../practices.d/SOTA-tmpp1kra.md). What was read: the abstract, §4.2
on handling large-dimensional tensors (merging and blocking, and Table 1 of
memory and compute per large-dimension method), the opening of §5 on the
experimental settings, the first paragraphs of §5.2.1 (fixed epoch budget),
and Appendix D.2 with Tables 3, 4 and 5. Not read: the algorithm sections
(§2–§3, including grafting, Algorithm 2's details and the root-inverse
computation), the distributed design of §4.1 beyond one paragraph, the
rest of §5's results (fixed wall-clock, fewer epochs, learning-rate
sensitivity), and the figures, none of which was rendered.

## Contribution

Not read in enough of the paper to state beyond the abstract. See the LIT
entry.

## Key insight

Not read.

## Assumptions

For the results below: ImageNet, ResNet-50, 90 epochs, 8 V100s at 128 per
GPU, Shampoo grafted from SGD and run with the Nesterov recipe's
hyperparameters, which were tuned for Nesterov (§5.2.1). Nothing here is a
language model or a transformer.

## Key results

- **Recompute interval** (Appendix D.2.1, Table 4; maximum block size
  1,024, otherwise Table 2's settings):

  | interval | val. acc. at 90 epochs | at Nesterov's wall-clock | steps/s | overhead |
  |---|---|---|---|---|
  | Nesterov | 76.937 | 76.937 | 2.373 | — |
  | 1 | 77.476 | 62.031 | 1.12 | 53.1% |
  | 20 | 77.495 | 75.444 | 2.07 | 12.80% |
  | 50 | 77.454 | 77.135 | 2.25 | 5.15% |
  | 100 | 77.442 | 77.473 | 2.32 | 1.98% |

  The paper: stale preconditioners recover "all of the accuracy gains
  obtained as when preconditioning at every step" at 50 or 100 steps. 50
  was used for every other experiment.
- **Maximum block size** (Table 5, interval 50): 8,192, 4,096, 2,048 and
  1,024 give 77.419, 77.266, 77.507 and 77.454 at 90 epochs, overhead
  8.40%, 7.54%, 6.70% and 5.15%. The paper reads the effect as much smaller
  than the interval's, about 1% overhead per doubling, and chose 2,048.
- **Main comparison** (§5.2.1): 77.44% (range 77.36–77.58) against
  Nesterov's 76.85% at 90 epochs, aggregated over 5 seeds, with an 8%
  wall-clock overhead.

## Claims

Not filled: this is a skim.

## Method

Of §4.2 only: large dimensions are handled by merging small dimensions
and blocking large ones into sub-tensors of at most
`max_preconditioner_dim`, each with full factors; alternatively by
diagonal AdaGrad on the whole tensor or by diagonal factors, listed in
that order from most to least memory (Table 1). The same hyperparameter
sets the threshold for all of them.

## Concepts

- **precondition_frequency** — steps between recomputations of the
  inverse roots; statistics are updated every step and the roots used in
  between are stale.
- **max_preconditioner_dim** — the block size for merging and blocking.

## Connections

An implementation of [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md)'s Shampoo. [LIT-157](../literature.d/LIT-157.md) runs this
implementation as its Shampoo and finds the recompute interval costing
loss on a 360M language model.

## Recommendations

- **R1** — On an image classifier of this kind, recompute Shampoo's roots
  every 50–100 steps. *Strength:* moderate, one model, run count for the
  table not stated.

## Bearing on the record

**First source of [SOTA-tmpu3f4z](../practices.d/SOTA-tmpu3f4z.md)** (recompute every few tens of steps):
Table 4 is the only measurement in favour in the record, and [LIT-157](../literature.d/LIT-157.md)
contests it at language-model scale.

**[SOTA-tmpp1kra](../practices.d/SOTA-tmpp1kra.md)** (diagonal fallback for large dimensions): Table 5
measures the blocking alternative, not the diagonal fallback, so it does
not bear on that practice's claim directly.

**[SOTA-165](../practices.d/SOTA-165.md)**'s "at most 10%" overhead is this paper's, measured with the
interval at 50; the overhead at interval 1 was 53%.

**The LIT entry's "validated by ablation on ImageNet ResNet-50"** is
right but hides the content: the ablations are of the recompute interval
and the block size, which are the two numbers a practitioner needs.

## Limitations

From what was read: one model and task; Tables 4 and 5 give no run count
or spread, while the main comparison gives 5 seeds; Shampoo inherited
Nesterov's tuned recipe rather than being tuned itself.

## Open questions

- Does the flat interval result hold for a language model? [LIT-157](../literature.d/LIT-157.md) says
  not at 360M; whether the difference is task, scale or grafting is open.
- How does the diagonal large-dimension method compare with blocking? It
  is offered and not measured in what was read.
