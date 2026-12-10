---
status: Proposed
promote_when: >-
  A second group training masked-diffusion or block-diffusion LMs from the
  start under a clipped mask-rate range and under U[0, 1], at matched
  tokens, above 110M parameters, evaluated on the same unclipped bound,
  with more than one seed per arm. What would not satisfy it: a further
  table of loss-estimator variance, which falls by construction when the
  extremes are cut, or a model trained only under a clipped range with no
  unclipped arm.
consensus: unreplicated
consensus_note: >-
  One group (MDLM's, LIT-tmpyzx4l), one model size, single runs. Training a
  one-step drafter fully masked (LIT-tmps4rqw, LIT-tmpeien5) is the extreme
  of the same direction, adopted for a different reason, matching the
  inference input, and is not a test of the variance criterion.
title: "When training a masked-diffusion LM, draw mask rates from a clipped range rather than U[0, 1], chosen to minimise the loss estimator's variance, and mask more heavily the smaller the block"
version: 1
tags:
- generative-modeling
- training-optimization
date: '2026-12-10'
source:
# LIT-tmpyzx4l (Block Diffusion) runs the schedule ablation against linear,
# logarithmic, square-root, square and cosine schedules (Table 8) and the
# range sweep with its variances (Table 2).
- LIT-tmpyzx4l
introduced_by:
# Block Diffusion (2025) first stated clipped, variance-chosen mask rates
# for masked diffusion. The variance criterion is Kingma et al.'s (LIT-446,
# SOTA-264), adapted.
- LIT-tmpyzx4l
implementations:
- kuleshov-group/bd3lms
summary: >-
  Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md). Sample each block's mask rate from
  U[β, ω] rather than U[0, 1], re-choosing β and ω by grid search during
  training to minimise the variance of the loss estimate. In a 3B-token
  fine-tune at 110M, scored on the unclipped bound, block 4 reached 29.21
  perplexity under U[0.45, 0.95] against 30.18 linear, and block 16 31.12
  under U[0.3, 0.8] against 31.72. Smaller blocks preferred heavier
  masking. Single runs; across clipped ranges the spread is at most 0.21.
---
<!-- inactive-ok-file: SOTA-264, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmptfl57: When training a masked-diffusion LM, draw mask rates from a clipped range rather than U[0, 1], chosen to minimise the loss estimator's variance, and mask more heavily the smaller the block

## What to do

When you train a masked (absorbing-state) diffusion language model, and
especially a block-diffusion one:

1. Draw each block's mask rate from U[β, ω] with 0 < β < ω < 1, instead of
   from the whole of [0, 1]. Leave out the nearly clean and nearly fully
   masked extremes.
2. Choose β and ω by the variance of the loss estimate, not by hand.
   Block Diffusion ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md)) re-runs a grid search over the range at
   every validation epoch, about every 5K steps, with a low-discrepancy
   sampler mapped into it.
3. Expect the best range to shift toward heavier masking as blocks shrink:
   U[0.45, 0.95] at block 4, U[0.3, 0.8] at block 16, in its runs.
4. Evaluate on the unclipped bound, as the paper does, so that the
   comparison with a model trained on U[0, 1] is on the same quantity.

## Why

**The bound does not care about the schedule; the trained model does.**
For masked diffusion in continuous time the bound is the same under any
schedule, but its Monte Carlo estimate is not, and cutting the extremes
cuts its variance. Block Diffusion ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md), Table 8)
fine-tunes 110M models for 3B tokens on LM1B and scores them all on the
linear, unclipped bound. At block 4, U[0.45, 0.95] reaches 29.21 against
30.18 for linear, 30.36 logarithmic and 31.41 square root, with loss
variance 6.24 against 23.45 for linear. At block 16, U[0.3, 0.8] reaches
31.12 against 31.72 linear, 31.43 square and 31.41 cosine, variance 3.58
against 7.62. That is about one perplexity point at block 4 and 0.6 at
block 16 over linear.

**Lower variance went with lower perplexity in every row.** In Table 2
(65B tokens under linear, then a 10B-token fine-tune), the range with the
lowest loss variance also had the lowest perplexity at block sizes 4, 16
and 128.

This is the variance criterion of [SOTA-264](SOTA-264.md), which takes Kingma et al.'s
([LIT-446](../literature.d/LIT-446.md)) argument for choosing a schedule's shape by the estimator's
variance, carried to a discrete masked process and applied to the
endpoints too. [SOTA-264](SOTA-264.md) fixes the endpoints against the bound instead; the
two have not been run against each other. It also points the same way as
[SOTA-188](SOTA-188.md)'s concentration of training noise away from the extremes, for a
different reason.

## Conditions

**The gains are small and single runs.** Across the four clipped ranges in
Table 2 perplexity moves by at most 0.21 per block size, while variance
moves by a factor of three to four (8.28 to 32.68 at block 4, 1.03 to 3.80
at block 128). Each cell is one run, scored with one Monte Carlo sample of
the bound per block. The one-point gain at block 4 is a 3B-token
fine-tune, not a full training run.

**It matters less as blocks grow.** At full sequence length, which is
MDLM, the schedule moves perplexity by about 0.2 points
([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md)). The case for it is strongest where blocks are small.

**110M, short contexts, likelihood only.** LM1B at 128 tokens and
OpenWebText at 1,024, one backbone, no sample-quality comparison across
schedules.

**At the limit of one-step drafting, mask everything.** A diffusion model
that drafts a block in one step sees a fully masked block at inference.
TiDAR trained its diffusion half fully masked and beat random masking by
about three points of average score at 1.5B ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Table 5, one
pair), and DFlash masks every position after a sampled anchor
([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)). That is the direction this practice predicts for small
blocks, chosen there to match the inference input rather than by variance.

## Source

Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md) — Block Diffusion, Table 8 and Table 2.
The reading is [NOTE-tmp58w8i](../notes.d/NOTE-tmp58w8i.md).

## Known implementations

- kuleshov-group/bd3lms, the authors' release.
