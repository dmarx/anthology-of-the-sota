---
status: Active
title: 'DistillSpec: Improving Speculative Decoding via Knowledge Distillation'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- analysis-and-evaluation
date: '2026-12-09'
published: '2023-10-12'
arxiv: '2310.08461'
first_author: 'Zhou'
keywords:
- 'speculative-decoding'
- 'draft-model'
- 'knowledge-distillation'
- 'on-policy-distillation'
- 'white-box-distillation'
- 'total-variation-distance'
- 'block-efficiency'
- 'lossy-speculative-decoding'
- 'draft-alignment'
implementations: []
extends:
- LIT-376
- LIT-680
compared_against:
- LIT-tmp3f6sn
summary: >-
  Zhou, Lyu et al. (ICLR 2024), [ARXIV-2310.08461](https://arxiv.org/abs/2310.08461). Distil the draft model
  on the target's logits before speculative decoding, which stays exactly
  lossless. With a 77M T5-Small drafter for a 3B T5-XL target on one TPUv4
  at batch 1, greedy, γ = 7, the wall-clock speedup over plain decoding
  rises from 1.36–2.36× to 1.57–2.53× on four tasks. Across all rows the
  distilled drafter is 2–24% faster than the undistilled one. The
  abstract's "10–45%" is the gain in percentage points of speedup, at the
  best KD method and block size per cell. Holding drafter,
  target and steps fixed, model-generated distillation data beats the fixed
  dataset everywhere. One-hot training on target outputs gets 48–79% of the
  best gain. The divergence that ranks first changes with task and
  temperature. Single runs.
---
<!-- inactive-ok-file: SOTA-tmpifrk2, SOTA-tmpwh6bc — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpjaeqc: DistillSpec: Improving Speculative Decoding via Knowledge Distillation

Zhou, Lyu, Rawat, Menon, Rostamizadeh, Kumar, Kagy and Agarwal (2023),
Google Research and Google DeepMind, [ARXIV-2310.08461](https://arxiv.org/abs/2310.08461), submitted 12
October 2023 and read at v2 (31 March 2024). Published at ICLR 2024.

## Key takeaways

- **Lossless, and what it changes is the drafter.** The verification is
  Leviathan et al.'s accept-reject rule from [LIT-376](LIT-376.md), unchanged.
  "DistillSpec enhances SD efficiency without any quality loss compared to
  the target model" (§4). The drafter is a separate, ordinary small model,
  fine-tuned before deployment to minimize a divergence from the target's
  next-token distribution. It reads only the target's logits at training
  time and nothing of the target at inference. The lossy variant
  (lenience functions on the acceptance ratio) is a separate experiment
- **Scale** (§5.1, B.2): T5 v1.1 encoder-decoders fine-tuned per task, a
  77M T5-Small drafter for a 3B T5-XL target, about 1/39 of its size. On
  XSum, CNN/DM, WMT EnDe and GSM8K. Plus a 33M drafter for a 234M
  decoder-only model on LM1B. Draft training is 300K steps at batch 32
  (Table B.1). Latency is measured on one TPUv4 at batch 1, mean of three
  repeats over 500 examples (B.4). The comparison is matched: same target,
  same γ, same hardware, and the undistilled baseline is the same T5-Small
  fine-tuned on the task's ground truth
- **The speedup, in the unit that decides** (Table C.1, γ = 7): XSum
  1.36× → 1.57× greedy, CNN/DM 2.07× → 2.53×, WMT 2.36× → 2.46×, GSM8K
  1.36× → 1.60×. As relative wall-clock gains over undistilled speculative
  decoding, the bars of Figure 1 are 4% (WMT, greedy) to 24% (CNN/DM,
  sampled), and the table's 36 rows 2–24%. The abstract's "10–45%"
  is the difference in speedup multiples read as percentage points (2.07×
  → 2.53× is "+46%"), with γ and method chosen per bar. The method is the
  best of five KD recipes per row. f-Distill, which needs teacher
  generations, wins 30 of 36 rows. On-policy GKD, the recipe the paper
  recommends, wins 6
- **Model-generated data, held against everything else** (Figure 2, Figure
  4, C.19–C.22). Drafter, target, steps and γ are fixed, and only the
  training data and the divergence vary. Distilling on a fixed
  ground-truth set is worst everywhere, and on XSum greedy adds 0.01–0.17
  to block efficiency against 0.45–0.53 for generated data. Data the
  drafter generates itself is about as good as data the target generates,
  at a fraction of the cost
- **Target outputs with one-hot labels get most of the way.** SeqKD trains
  on target generations without the target's logits. In Figure 2 (γ = 7,
  read from the plot) it reaches about 48% of the best recipe's gain on
  XSum, 79% on CNN/DM and 74% on GSM8K, and it is second on GSM8K. White-box
  logits add the rest on two of four tasks
- **The theoretically right divergence is not the best one.** Acceptance
  is one minus the total variation distance (TVD) between draft and target,
  so TVD is the principled loss (Eq. 3). In the four recipe grids
  (Figure 4, C.20, C.22) it ranks first in none. The best cell is FKL,
  JSD or RKL depending on task and temperature. The authors make the
  divergence a hyperparameter. The cells are single runs, and many
  differences are 0.01–0.05 in block efficiency
- **Drafter quality is not drafter usefulness** (Figure 5a). Across
  recipes, a drafter's own GSM8K accuracy is only weakly correlated with
  the speedup it gives
- **The "6–10×" is not a speculative-decoding speedup.** It compares raw
  T5-XXL decoding (relative latency 17.3 and 15.0) with speculative decoding
  of a smaller target distilled from XXL, read from Figure 6 as XL (2.7 and
  1.4). The output is therefore not XXL's. Quality moves from 23.1 to 23.0
  Rouge-2 and from 33.1 to 34.8 GSM8K accuracy (§5.3)
- **Theorem 4.1** bounds the acceptance rate below by the TVD loss on the
  drafter's own samples, linear in that loss and quadratic in the maximum
  length T. The main text states the constant as T·E[T/L_p], and the
  appendix proof ends at 2T²/L_p. The bound is vacuous unless the loss is
  below about L_p/(2T²)

## Standing in the anthology

**Filed as the record's controlled evidence about training a drafter.**
It extends [LIT-376](LIT-376.md): Leviathan et al. made "any model that exposes logits"
a valid drafter, chosen on acceptance rate, and this paper trains the
drafter for that acceptance rate. It takes Leviathan's Corollary 3.6
(acceptance is one minus TVD) as its objective, and extends Leviathan's
lenience function to three families. It extends [LIT-680](LIT-680.md): this is Hinton's
teacher-student distillation with a different goal. The student is judged
on agreement with the teacher, not on the task, and the temperatures are
fixed at 1 because a raised temperature would train away from the
distribution the target samples from (B.3; not ablated). Read in full:
[NOTE-tmplwwrm](../notes.d/NOTE-tmplwwrm.md).

**Compared against later.** SpecDiff-2 ([LIT-tmp3f6sn](LIT-tmp3f6sn.md)) runs DistillSpec-style
distillation as the alignment baseline for its diffusion drafter, at
Qwen2.5-14B for 40K steps, and reports +65% block efficiency for its
streak-distillation against +48% for DistillSpec. That is one run per arm,
with distillation prompts drawn from the evaluation benchmark. SpecDiff
([LIT-tmpltvjx](LIT-tmpltvjx.md)) aligns its Vicuna drafter by distillation after this paper
and does not ablate the step.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "10–45% speedups over standard SD" is
the difference of two speedup multiples, chosen per bar at the best KD
method and block size. As a wall-clock ratio against the same undistilled
drafter it is 4–24% at those bars and 2–24% across Table C.1. "An average speedup of 26%" on 23
BIG-Bench Hard tasks is 1.93× → 2.21× and 1.78× → 2.02×, which is 13–15%.
The 6–10× swaps the 11B target for a distilled 3B one and is not lossless
against the model it is compared with. Figure 2 is labelled temperature
sampling (§5.1). Its values are Table C.1's greedy rows, and the related
work cites it for a claim about non-greedy sampling.

**What it does not cover.** Batch above 1, a target above 11B, chat or
instruction models, drafters that read the target's features, tree
verification, and parallel drafters. The undistilled baseline is a drafter
fine-tuned on the task's ground truth, not an off-the-shelf small model.

Its recipe grids are the evidence for [SOTA-tmpifrk2](../practices.d/SOTA-tmpifrk2.md): with the divergence held fixed, drafter-generated data beat the fixed dataset in all 16 cells, and the divergence ranking did not follow the decoding mode. Its model-garden study (§5.3, Figure 6, Figures C.29–C.30) is the evidence for [SOTA-tmpwh6bc](../practices.d/SOTA-tmpwh6bc.md), which serves a distilled smaller target with a distilled drafter and records that most of the 6–10× is the replacement and that under sampling on GSM8K it lost quality that exact speculation on the large model kept.

Its abstract's "10–45%", percentage points of speedup that are 4–24% as a ratio, is [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s case for quoting gains as ratios of speedups.
