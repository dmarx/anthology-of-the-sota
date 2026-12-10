---
status: Proposed
promote_when: >-
  A group other than SpecDiff-2's comparing the streak objective with a
  per-token distillation objective on the same one-pass drafter, target,
  data and compute, evaluated on prompts held out of the alignment data,
  with acceptance length and tokens per second and more than one run per
  arm. What would not satisfy it: a streak-aligned drafter reporting a
  speedup over plain decoding or over another drafter, which does not
  isolate the objective; or a comparison distilled and evaluated on the
  same prompts, as Figure 12's is.
consensus: unreplicated
consensus_note: >-
  One group (SpecDiff-2, LIT-tmp3f6sn), one verifier for the head-to-head
  comparisons, single runs, plots only, and the per-token baseline is the
  paper's own adaptation of DistillSpec. No other paper in the record
  trains a drafter on this objective.
title: "When aligning a one-pass diffusion drafter to its target, train it to maximize the expected accepted streak over the whole draft window, not per-token agreement"
version: 1
tags:
- inference-optimization
- generative-modeling
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmp3f6sn (SpecDiff-2) compares streak-distillation with its
# adaptation of DistillSpec at equal steps (Figure 12) and with an
# autoregressive-style objective by position (Figure 2), and measures its
# gain over no alignment on two verifiers (Figure 7, Table 3).
- LIT-tmp3f6sn
introduced_by:
# SpecDiff-2 (2025) introduces streak-distillation.
- LIT-tmp3f6sn
extends:
- SOTA-227
compared_against:
- SOTA-tmpifrk2
implementations: []
summary: >-
  Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md). A drafter that fills its block in
  one pass gives each position a marginal that does not see the drafted
  tokens to its left, and a drafted token counts only if every token before
  it was accepted. SpecDiff-2 fine-tunes its 7B diffusion drafter to
  maximize the expected accepted streak over the window. Against its
  adaptation of DistillSpec's per-token objective, at equal steps on
  Qwen2.5-14B, acceptance length rose 65% over the base drafter against
  48%. Against no alignment, speedup rose roughly a quarter on two
  verifiers. One group, single runs, read from plots, and the head-to-head
  comparison was distilled on its own evaluation prompts.
---
<!-- inactive-ok-file: SOTA-tmph6mmk, SOTA-tmpifrk2, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpg5n20: When aligning a one-pass diffusion drafter to its target, train it to maximize the expected accepted streak over the whole draft window, not per-token agreement

## What to do

When you fine-tune a drafter that produces a whole block of marginals in
one pass (a diffusion drafter, [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) to a frozen target for
[SOTA-227](SOTA-227.md)'s decoding:

1. Sample continuations from the target for your prompts.
2. For each continuation, take the drafter's probability of each target
   token at each draft position, given only the prefix.
3. Maximize the sum, over window positions m, of the product of those
   probabilities up to m: the expected number of tokens a draft would have
   accepted in a row. Do not minimize a per-position divergence averaged
   over the window, and do not weight only the first position.

## Why

**Acceptance is a streak, and a one-pass drafter's positions are not
conditioned on each other.** Under the accept-reject rule, position j
counts only if positions 1 to j−1 were accepted, so the expected number of
accepted tokens is a sum of products of per-position acceptances
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md), Eq. 3). An autoregressive drafter conditions each position
on the tokens it drafted before it, so a per-token objective trains it on
the situation it will draft in. A one-step denoiser draws every position
from the prefix alone, so an objective that treats positions alike, or
favours the first, spends effort on positions that will rarely be reached
and under-trains the early ones that decide the streak. SpecDiff-2's
objective (Definition 5.1) weights each position by the chance that it is
reached, which is what the streak rewards.

**At equal steps it beat a per-token objective.** On Qwen2.5-14B-Instruct,
after 40K steps (about 50 GPU-hours) each, streak-distillation raised the
drafter's acceptance length 65% over the base drafter, and the paper's
window-averaged adaptation of DistillSpec, the per-token distillation that
[SOTA-tmpifrk2](SOTA-tmpifrk2.md) recommends for autoregressive drafters, 48% ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md),
Figure 12).
That is about 11% more accepted tokens per cycle for the streak objective.
Against an autoregressive-style objective after 20K steps, evaluated on
Alpaca, it accepted later window positions about 3.2× as often on average
(Figure 2), the per-token objective's acceptance falling quickly after the
first few positions.

**It is cheap and pays early.** Against the unaligned drafter, streak
alignment alone on Math500 took Qwen2.5-14B from 2.55× to about 3.15× by
10K steps and 3.1–3.27× to 60K, and Qwen2.5-72B from 3.15× to 3.94× by 5K
steps and 3.94–4.18× after (Figure 7, read from the plot, about ±0.03×),
within about 75 GPU-hours (§7.3). With the paper's test-time selection
added ([SOTA-tmph6mmk](SOTA-tmph6mmk.md)), Math500 speedup over the unaligned drafter rose from
3.19× to 4.62× at 72B and 2.51× to 3.65× at 14B (Table 3).

## Conditions

**The head-to-head comparison is weak.** Figure 12 is one verifier, one
run per arm, read from bars, and both arms were distilled on Math500
prompts, the benchmark the paper evaluates on; the Qwen alignment set also
includes GSM8K, Alpaca and LiveCodeBench prompts (Appendix B.7), against
the paper's statement that every benchmark lies outside its fine-tuning
data. The DistillSpec arm is the paper's own adaptation, an average of
position-wise acceptances over the window, not DistillSpec's recipe as
[SOTA-tmpifrk2](SOTA-tmpifrk2.md) states it.

**It is about drafters whose positions are independent given the prefix.**
For an autoregressive drafter, per-token distillation on generated text
([SOTA-tmpifrk2](SOTA-tmpifrk2.md)) already trains each position in the context it will draft
in, and no paper here tests the streak objective there. Whether a block
drafter conditioned on the target's hidden states ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)) gains
from it is untested too; DFlash instead decays its per-position loss weight
along the block, which points the same way by a cruder rule.

**Large drafters, batch 1, research harness.** The drafters are 7B
diffusion LMs for 14B–72B targets, run in Hugging Face on A100s at what is
evidently batch 1.

## Source

Sandler et al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) — SpecDiff-2, the objective and its
comparisons.

## Known implementations

-
