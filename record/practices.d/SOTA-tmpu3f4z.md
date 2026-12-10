---
status: Proposed
promote_when: >-
  A sweep of the recompute interval for Shampoo (or K-FAC) on a language
  model at the scale where LIT-157 measured its degradation, or above,
  reporting loss against wall-clock and time to a target loss rather than
  loss at a fixed step count, with more than one run per interval. If the
  interval that minimizes time to target is tens of steps, promote; if it
  is one or a few, this is Rejected for that setting. What would not
  satisfy it: another accuracy-at-fixed-epochs table on an image model,
  which is the evidence already held, or a SOAP result, which is
  SOTA-168's claim.
consensus: contested
consensus_note: >-
  Two measurements in the record disagree about Shampoo. LIT-158 (ImageNet
  ResNet-50, grafted from SGD) finds validation accuracy flat from
  recomputing every step to every 100 while overhead falls from 53% to 2%.
  LIT-157 (a 360M language model, the same Shampoo implementation) finds
  final loss worsening steadily from every step to every 100. Shampoo's
  and K-FAC's own papers assert it without measuring. Wide use of a
  recompute interval in implementations is adoption, not evidence (DP-005).
title: "Recompute a Kronecker-factored preconditioner's inverse or root every few tens of steps, not every step"
version: 1
tags:
- training-optimization
- systems-optimization
date: '2026-12-10'
source:
# LIT-158 holds the only measurement in favour: its Table 4 sweeps the
# interval at 1, 20, 50 and 100 on ImageNet ResNet-50. LIT-tmpq1m62 and
# LIT-tmp5wimr state the instruction for Shampoo (every 20–100 steps) and
# K-FAC (every 20) and measure nothing about it.
- LIT-158
- LIT-tmpq1m62
- LIT-tmp5wimr
introduced_by:
# K-FAC (2015) recomputed its inverses every 20 iterations; Shampoo (2018)
# its roots every 20–100 steps. The earlier is K-FAC.
- LIT-tmp5wimr
contested_by:
- LIT-157
implementations: []
summary: >-
  Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md), and Gupta et al. (2018),
  [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md), recompute their factor inverses or roots every 20 to 100
  steps and say it costs little, without measuring it. Shi et al. (2023),
  [LIT-158](../literature.d/LIT-158.md), measured it for Shampoo on ImageNet ResNet-50: 77.48% at every
  step, 77.44% at every 100, overhead 53% down to 2%. Vyas et al. (2024),
  [LIT-157](../literature.d/LIT-157.md), found the opposite on a 360M language model: loss worsens
  steadily as the interval grows, to most of Shampoo's lead over AdamW at
  100 steps. Contested, and the two differ in task, scale and grafting.
---
<!-- inactive-ok-file: SOTA-168 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpu3f4z: Recompute a Kronecker-factored preconditioner's inverse or root every few tens of steps, not every step

## What to do

Update the factor statistics of a Kronecker-factored preconditioner every
step, but recompute their inverses (K-FAC) or inverse roots (Shampoo) only
every few tens of steps, and precondition with the stale result in between.
[LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) used 20 for K-FAC, [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) 20 to 100 for Shampoo, and
[LIT-158](../literature.d/LIT-158.md) 50 for Shampoo on ImageNet. Measure what the interval costs on your
own task before trusting it, because on a language model it cost Shampoo
most of its advantage (below). If the preconditioner is Shampoo and the
loss at a long interval matters, [SOTA-168](SOTA-168.md)'s SOAP is the record's answer: it
keeps updating its statistics inside the stale basis and degraded far less.

## Why

**The cost is in the inverse.** Inverting or taking roots of the factors is
cubic in their size and, in [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md)'s words, harder to parallelize on
GPUs than the rest of the step (§8). Doing it every step dominated
Shampoo's overhead in [LIT-158](../literature.d/LIT-158.md)'s measurement.

**On ImageNet, the interval cost no accuracy.** [LIT-158](../literature.d/LIT-158.md)'s Table 4 (Appendix
D.2.1) trains ResNet-50 for 90 epochs with Shampoo grafted from SGD and the
maximum block size at 1,024, varying only the recompute interval:

| interval | val. accuracy at 90 epochs | at Nesterov's wall-clock | overhead |
|---|---|---|---|
| 1 | 77.476 | 62.031 | 53.1% |
| 20 | 77.495 | 75.444 | 12.80% |
| 50 | 77.454 | 77.135 | 5.15% |
| 100 | 77.442 | 77.473 | 1.98% |

Nesterov SGD reached 76.937. The accuracy at a fixed epoch budget moves by
less than 0.06 points across the sweep, and at equal wall-clock only the
long intervals beat the baseline. The paper concludes that the accuracy of
preconditioning every step can be recovered "by using preconditioners
updated every 50 or 100 steps, with only a 2-5% computational overhead".
The run count per row is not stated.

**K-FAC's and Shampoo's own papers assert it.** [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) recomputed every
20 iterations because "the curvature of the objective stays relatively
stable during optimization, especially in the later stages", and reports
"only a modest decrease in the quality of the updates" (§8), with no figure.
[LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) recomputed every 20–100 steps and says it "had almost no
impact on accuracy" (§6), on models of 1.65M to 13.5M parameters, also with
no figure.

## The measurement against it

[LIT-157](../literature.d/LIT-157.md) sweeps the interval for Shampoo, using [LIT-158](../literature.d/LIT-158.md)'s implementation, on
a 360M language model at a 2M-token batch (Figure 1, right, and §6.2). Each
interval gets a learning-rate sweep over the three best rates found at
interval 10. Read from the plot, so approximate: final test loss about
2.824 at every step, 2.833 at 3, 2.868 at 10, 2.898 at 32 and 2.932 at 100,
against AdamW's 2.943. Shampoo still beats AdamW at every interval, as the
paper says, but at 100 steps it keeps about a tenth of its lead, and at 10
it has already lost about a third. The paper's summary: recomputing less
often "leads to performance degradation that worsens with this frequency".
SOAP in the same sweep goes from about 2.820 to 2.823 at 10 and 2.869 at
100.

That is a measurement at fixed steps. [LIT-157](../literature.d/LIT-157.md) does not report the
wall-clock of the short intervals, so it shows what the interval costs in
loss and not that a short interval is faster to a target. It is still the
reason this practice is `contested` and not merely unreplicated.

## Conditions

**The two measurements differ in almost everything but the
implementation**: an image classifier at 90 epochs with Shampoo grafted
onto SGD's step size ([LIT-158](../literature.d/LIT-158.md)) against a language model at 360M
([LIT-157](../literature.d/LIT-157.md)); accuracy at a fixed epoch budget against final loss. Which of
those differences matters is not known. The scale and the task both point
the same way: the setting closer to what the record's practices train is
the one where the interval hurt.

**K-FAC has no measurement at all** in the record. Its interval was 20,
with the factor statistics themselves averaged over many steps with decay
min(1 − 1/k, 0.95) ([LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) §5), which is a different staleness from
Shampoo's sums.

**What [SOTA-165](SOTA-165.md) assumes.** [SOTA-165](SOTA-165.md)'s overhead budget ([LIT-158](../literature.d/LIT-158.md)'s "at most
10%") is measured with amortized recomputation. If the interval has to be
short at language-model scale, that budget is not the one that applies
there.

## Source

Shi et al. (2023), [LIT-158](../literature.d/LIT-158.md) — [ARXIV-2309.06497](https://arxiv.org/abs/2309.06497), Appendix D.2.1, Table 4.
Gupta, Koren and Singer (2018), [LIT-tmpq1m62](../literature.d/LIT-tmpq1m62.md) — [ARXIV-1802.09568](https://arxiv.org/abs/1802.09568).
Martens and Grosse (2015), [LIT-tmp5wimr](../literature.d/LIT-tmp5wimr.md) — [ARXIV-1503.05671](https://arxiv.org/abs/1503.05671).
Against: Vyas et al. (2024), [LIT-157](../literature.d/LIT-157.md) — [ARXIV-2409.11321](https://arxiv.org/abs/2409.11321), Figure 1 and §6.2.

## Known implementations

- Distributed Shampoo (Meta's PyTorch implementation): the interval is the
  `precondition_frequency` setting, 50 in [LIT-158](../literature.d/LIT-158.md)'s experiments.
