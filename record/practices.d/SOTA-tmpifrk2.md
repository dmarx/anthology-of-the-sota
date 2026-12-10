---
status: Proposed
promote_when: >-
  A second group training the same autoregressive drafter for the same
  target and the same steps on a fixed dataset and on model-generated text,
  with the divergence held fixed, on a decoder-only target above 7B that is
  a chat or instruction model, reporting acceptance or wall-clock speedup
  with more than one trained drafter per arm. What would not satisfy it: a
  drafter paper reporting that its distilled drafter beats an undistilled
  one, which says alignment helps and not which data to align on; or a
  library shipping on-policy drafter training, which is adoption (DP-005).
consensus: unreplicated
consensus_note: >-
  The controlled comparison of data sources is one group's (LIT-tmpjaeqc,
  Google, 77M drafter for a 3B T5 target, single runs). SpecDiff-2
  (LIT-tmp3f6sn) is a second group finding that distillation of this kind
  raises a 7B diffusion drafter's acceptance, but it does not vary the data
  source and reports a different objective beating it. Drafters trained on
  target-regenerated responses (DFlash, EAGLE-3) are adoption of generated
  data, not a test of it. On-policy distillation of students in general
  (GKD, arXiv 2306.13649) is not in the record.
title: "Distil a separate drafter on the target's logits over generated text, not a fixed dataset; the drafter's own samples are the cheap source"
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- data-pipeline
date: '2026-12-10'
source:
# LIT-tmpjaeqc (DistillSpec) holds drafter, target, steps and block size
# fixed and varies the training data and the divergence: the whole claim.
# LIT-tmp3f6sn (SpecDiff-2) runs DistillSpec-style distillation as a
# baseline on a 7B diffusion drafter at 14B, a second group and a larger
# scale, where a sequence-level objective beat it.
- LIT-tmpjaeqc
- LIT-tmp3f6sn
introduced_by:
# DistillSpec first stated drafter distillation on the drafter's own
# samples, scored by the target, as the recipe for speculative decoding.
# Online speculative decoding (arXiv 2310.07177) is concurrent and not in
# the record.
- LIT-tmpjaeqc
extends:
- SOTA-227
implementations: []
summary: >-
  Zhou et al. (2023), [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md). Before speculative decoding, fine-tune
  the small drafter to match the target's next-token distribution along
  sequences a model generated, scoring each position with the target's
  logits. With drafter, target and steps fixed, the drafter's own
  generations beat the fixed dataset in all 16 divergence-and-decoding
  cells, by 0.12–0.47 tokens per block, and came within 0.05 of the
  target's generations or beat them, at no target-generation cost. No
  divergence ranked first consistently. 77M drafter, 3B target, batch 1,
  single runs.
compared_against:
- SOTA-tmpg5n20
extended_by:
- SOTA-tmpwh6bc
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpg5n20, SOTA-tmpo8yhr, SOTA-tmpwh6bc — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpifrk2: Distil a separate drafter on the target's logits over generated text, not a fixed dataset; the drafter's own samples are the cheap source

## What to do

When the drafter for [SOTA-227](SOTA-227.md) is a separate small model with its own weights
and you can read the target's logits at training time:

1. Take prompts from the task you will serve.
2. Generate continuations from the **drafter** at temperature 1. Generations
   from the target are as good or slightly better, and cost a large-model
   decoding run per example; a mix of the two is also fine.
3. Run the target once over each generated sequence to get its next-token
   distribution at every position, and minimise a divergence between the
   target's and the drafter's distributions, averaged over tokens. Keep both
   temperatures at 1.
4. Do **not** distil on the fixed dataset the target was fine-tuned on, and
   do not stop at one-hot labels from target outputs when the logits are
   available.
5. Start from forward KL or JSD. Treat the divergence as a hyperparameter
   only if you will measure acceptance on your own prompts and decoding
   temperature; do not pick total variation distance because the theory
   names it.

Verification is unchanged, so the output is still exactly the target's.

## Why

**Acceptance is agreement, measured where the drafter will be.** The
acceptance rate of [SOTA-227](SOTA-227.md)'s rule is one minus the total variation
distance between the two next-token distributions, along the sequences
actually being drafted. [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md) (DistillSpec) turns that into a
training objective and argues the training sequences should look like the
ones verified, not like a dataset neither model reproduces. Its Theorem 4.1
proves that a small divergence on the drafter's own samples bounds
acceptance on the target's, which is what licenses the cheap data source.
The bound is linear in the loss and quadratic in length, and vacuous unless
the loss is very small, so it is a justification and not a prediction.

**The data source is the controlled finding.** DistillSpec's recipe grids
(Figure 4, C.20, C.22) hold the 77M T5-Small drafter, the 3B T5-XL target
and the 300K steps fixed and vary the data source against four
divergences, on XSum and GSM8K, greedy and sampled. In all 16 columns, with
the divergence held fixed, drafter-generated data beats the fixed
ground-truth set: by 0.29–0.47 tokens per block on XSum greedy, 0.31–0.41 on
XSum sampled, 0.12–0.38 on GSM8K greedy and 0.12–0.20 on GSM8K sampled.
Target-generated data beats drafter-generated data in 14 of 16 columns, by
0.01–0.05; the drafter's own data wins the two GSM8K forward-KL columns,
once by 0.26. The training curves (Figure 3a, C.12–C.14) show why the fixed
set loses: acceptance plateaus and declines after about 40K steps, while
generated data keeps improving to 300K.

**The wall-clock gain is modest and real.** In Table C.1, at batch 1 on one
TPUv4, the distilled drafter beats the same drafter fine-tuned on ground
truth in all 36 rows, by 2–24% in wall-clock speedup (greedy, γ = 7: XSum
1.36× → 1.57×, CNN/DM 2.07× → 2.53×, WMT 2.36× → 2.46×, GSM8K 1.36× →
1.60×). Each row is the best of five recipes. f-Distill, which mixes
drafter and target generations, wins 30 rows and the purely on-policy GKD
6; the paper reports GKD reaching the best acceptance per hour of training
(Figure 3a, XSum) because it needs no target generation.

**The target's logits add to its text.** One-hot training on target
outputs (SeqKD) reaches about 48%, 79% and 74% of the best recipe's gain in
block efficiency on XSum, CNN/DM and GSM8K (Figure 2, read from the plot)
and is level on WMT. Supervision from the full distribution adds the rest
on two of four tasks.

**It reached a second group and a larger drafter, as a baseline.**
[LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) (SpecDiff-2) applied DistillSpec-style distillation to a 7B
diffusion drafter for Qwen2.5-14B and raised its block efficiency by 48%
over the base drafter after 40K steps (Figure 12). Its own
streak-distillation, which aligns the whole draft window, raised it by
65%. That is one run per arm, distilled on Math500 prompts that are also
its evaluation set, and it does not vary the data source.

## Conditions

**"Match the divergence to the decoding" is not a rule the evidence
gives.** DistillSpec's abstract says to tailor the divergence "to the task
and decoding strategy", and its recommendation is to tune it. The best cell
is JSD on XSum under both greedy and sampled decoding, forward KL on GSM8K
greedy and reverse KL on GSM8K sampled; total variation distance is best in
none. Within the drafter-generated row the divergence moves block
efficiency by 0.04, 0.11, 0.23 and 0.04 across the four grids, against
0.12–0.47 for the data source. No mapping from decoding mode to divergence
holds across both tasks, and every cell is one trained drafter with no
variance. What the grids support is that the divergence matters less than
the data, except on one task.

**Scale and setting.** Task-specialised T5 encoder-decoders, a 77M drafter
for a 3B target, plus a 33M drafter for a 234M decoder-only LM1B model.
Batch 1, one chain of γ ≤ 7, no tree, no chat or instruction model, no
decoder-only target above 234M in the controlled grids. The undistilled
baseline was already fine-tuned on the task, so the gain is over a
specialised drafter, not an off-the-shelf one. The distilled drafter does
travel: distilled on GSM8K, it raised the speedup on 23 BIG-Bench Hard tasks
from 1.93× to 2.21× greedy and from 1.78× to 2.02× sampled, 13–15% in wall
clock, and it sped up a larger T5-XXL target on all five datasets
([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md), §5.1 and Figure C.1, one group).

**Single runs.** One trained drafter per cell. Latency is a mean of three
timing repeats; block efficiency and the recipe grids have no variance.
The headline speedups are the best recipe and block size per row, chosen
on the evaluation sets.

**Quote it as a wall-clock ratio.** The abstract's "10–45%" is percentage
points of speedup multiple at the best recipe per bar; as a ratio against
the same undistilled drafter it is 4–24%.

**It is for an autoregressive drafter with its own weights.** Theorem 4.1
uses the drafter's autoregressive factorisation. For a drafter that fills
its block in one pass ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) found a per-token objective
aligned later positions worse than an objective over the whole accepted
streak. Whether on-policy data helps a drafter that reads the target's
features (EAGLE, [SOTA-229](SOTA-229.md)) is not tested anywhere in the record.
The nearest test is EAGLE's Table 6 ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)): answers regenerated by
the target, against the fixed ShareGPT answers, moved its feature-reading
head from 2.78× to 2.88× on MT-bench, one comparison. That is
target-generated data, not the drafter's own samples, and not logit
supervision.

**The target moves, and the drafter has to follow.** A drafter distilled
against one checkpoint is aligned to that checkpoint; nothing here measures
how fast the gain decays when the target is post-trained again.

Distilling the target itself into a smaller model and serving that with a drafter distilled onto it is [SOTA-tmpwh6bc](SOTA-tmpwh6bc.md), which is lossy against the original target and owes most of its gain to the replacement.

SpecDiff-2's whole-window objective, which beat this practice's per-token distillation on a one-pass diffusion drafter in its Figure 12, is filed as [SOTA-tmpg5n20](SOTA-tmpg5n20.md).

## Source

Zhou et al. (2023), [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md) — DistillSpec, the controlled comparison.
Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) — SpecDiff-2, the baseline at 14B.

## Known implementations

-
