---
number: 490
status: Skimmed
formerly:
- NOTE-tmpnkb4u
paper: 'LIT-157'
title: 'SOAP: Improving and Stabilizing Shampoo using Adam'
version: 1
date: '2026-12-10'
summary: >-
  A partial reading for one question, how often to recompute the
  preconditioner. At 360M with a 2M-token batch, Shampoo's final test loss
  worsens steadily as the recompute interval grows from 1 to 100 steps
  (about 2.824 to 2.932, read from Figure 1), staying below AdamW's about
  2.943 throughout; SOAP's worsens much more slowly (about 2.820 to 2.869).
---
<!-- pattern-ok-file: retired-citations SOTA-168, SOTA-595 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-490: SOAP: Improving and Stabilizing Shampoo using Adam

Skimmed on 2026-12-10, from the arXiv v2 PDF as extracted text, while
filing [SOTA-595](../practices.d/SOTA-595.md). What was read: the abstract's sentence on
recomputation frequency, the contribution bullets, Figure 1's caption and
its right panel (rendered from the PDF and read off the plot), §6.2 on the
frequency of finding eigenvectors, the appendix paragraph describing the
frequency sweeps, and Appendix B on GaLore. Not read: the derivation of the
Shampoo–Adafactor equivalence, the algorithm sections, the efficiency
analysis of §5, the batch-size experiments of §6.3, the overhead figure
(Figure 7) and the rest of the appendices. The record's account of the
equivalence ([LIT-157](../literature.d/LIT-157.md)'s own key takeaways) is not checked by this reading.

## Contribution

Not read in enough of the paper to state. See the LIT entry.

## Key insight

Not read. The derivation was not opened.

## Assumptions

What applies to the frequency result: language models at 360M (the
sweep) and 660M (the headline curves), token batch 2M, models and data as
in the experimental sections that were not read. Shampoo is run through
the Distributed Shampoo implementation ([LIT-158](../literature.d/LIT-158.md)), per Figure 1's caption.

## Key results

- **Recompute interval, Figure 1 right** (360M, 2M batch; read from the
  rendered plot, approximate). Final test loss:

  | interval | 1 | 3 | 10 | 32 | 100 |
  |---|---|---|---|---|---|
  | Shampoo | 2.824 | 2.833 | 2.868 | 2.898 | 2.932 |
  | SOAP | 2.820 | 2.819 | 2.823 | 2.837 | 2.869 |

  AdamW, a horizontal line, at about 2.943. Shampoo keeps about a tenth of
  its lead over AdamW at interval 100 and loses about a third of it by 10.
- **§6.2 in the paper's words**: "For all frequencies we tried from 1 to
  100, both optimizers outperform AdamW"; "At frequency 1, SOAP and Shampoo
  are quite close"; at higher frequencies both degrade, "but SOAP's
  performance degrades significantly slower than Shampoo's".
- **Headline, Figure 1 caption** (660M, interval 10): SOAP tuned to
  AdamW's terminal loss with a shorter schedule takes at least 40% fewer
  iterations and 35% less wall-clock than AdamW, and about 20% fewer than
  Shampoo on both. The curves themselves were not read off.
- **GaLore** (Appendix B): at 210M it beat AdamW and lost to Shampoo, best
  final loss 3.12 against Shampoo's 3.10, so it was not run larger.

## Claims

Not filled: this is a skim.

## Method

Of the frequency sweep only: for each interval, a learning-rate sweep over
the three best rates found at interval 10, other hyperparameters held at
their interval-10 optima (appendix on hyperparameters). Run counts are not
stated in what was read. The headline comparisons use interval 10.

## Concepts

- **Preconditioning frequency** — the number of steps between
  recomputations of the eigenvectors (SOAP) or the inverse roots (Shampoo).
  The paper's one hyperparameter beyond Adam's.

## Connections

The Shampoo it measures is [LIT-158](../literature.d/LIT-158.md)'s implementation of [LIT-924](../literature.d/LIT-924.md)'s
algorithm. [LIT-158](../literature.d/LIT-158.md) measured the same knob on ImageNet ResNet-50 and found
accuracy flat across intervals 1 to 100 (its Table 4).

## Recommendations

- **R1** — If you must recompute a Kronecker-factored preconditioner
  infrequently, prefer SOAP's form, which keeps updating its second moments
  inside the stale basis. *Strength:* moderate for the comparison at 360M
  (one sweep). This is [SOTA-168](../practices.d/SOTA-168.md)'s claim.

## Bearing on the record

**Contests [SOTA-595](../practices.d/SOTA-595.md)** (recompute every few tens of steps), filed with
this paper in `contested_by`, against [LIT-158](../literature.d/LIT-158.md)'s flat ImageNet result. The
measurement is loss at fixed steps; the paper does not report the
wall-clock of short intervals, so it shows what an interval costs in loss
and not that a short interval reaches a target sooner.

**Supports [SOTA-168](../practices.d/SOTA-168.md)'s "failure mode" paragraph** with the numbers above.
One correction to how the record compresses it: the LIT entry and [SOTA-168](../practices.d/SOTA-168.md)
say infrequent eigendecomposition "degrades performance, and worse the
less often you do it", which is right, but drop that Shampoo still beats
AdamW at every interval tried.

**[SOTA-165](../practices.d/SOTA-165.md)'s overhead budget** ([LIT-158](../literature.d/LIT-158.md)'s at most 10%) was measured with
amortized recomputation, which this sweep says costs Shampoo loss at
language-model scale.

## Limitations

From what was read: one model size for the sweep, plot readings only, run
counts not stated, and no wall-clock per interval.

## Open questions

- Does Shampoo at a short interval reach a target loss sooner in
  wall-clock than at interval 10 or 100? The sweep does not say.
- Is the gap between this result and [LIT-158](../literature.d/LIT-158.md)'s flat one about task (language
  against images), scale, or grafting? Neither paper varies those.
- A full reading should check the equivalence derivation and the 660M
  headline curves, which this skim did not open.
