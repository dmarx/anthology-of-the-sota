---
status: Proposed
promote_when: >-
  A second group, on a different target, ablating the path search alone
  against the per-position argmax of the same diffusion drafter at a fixed
  draft length, with a causal scorer not fitted on the evaluation tasks'
  own data (a generic n-gram model or a small causal LM), reporting
  tokens per second with more than one run. What would not satisfy it: a
  diffusion drafter with path search reporting a speedup over plain
  decoding or over an autoregressive drafter, which does not isolate the
  search; or a result under sampling with the proxy acceptance ratio,
  which is not exact.
consensus: unreplicated
consensus_note: >-
  One group (DiffuSpec, LIT-tmpjs8q8), one drafter and one target, batch
  1, greedy, one evaluation, and two tables of the same ablation that
  disagree on every component's size while agreeing on its direction.
  Aligned or target-conditioned diffusion drafters (SpecDiff-2, DFlash)
  verify their sampled block directly, so the field has not taken it up.
title: "When an off-the-shelf diffusion LM drafts under greedy decoding, verify a left-to-right path searched through its per-position candidates with a causal scorer, not its per-position argmax"
version: 1
tags:
- inference-optimization
- generative-modeling
date: '2026-12-10'
source:
# LIT-tmpjs8q8 (DiffuSpec) ablates its causal-consistency path search on
# and off, with and without adaptive draft length (Table 2, and per task
# in Table 4), and times it (Figure 6).
- LIT-tmpjs8q8
introduced_by:
# DiffuSpec (2025) introduces causal-consistency path search for a
# diffusion drafter.
- LIT-tmpjs8q8
extends:
- SOTA-227
implementations: []
summary: >-
  Li et al. (2025), [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md). A bidirectional diffusion LM fills each
  draft position knowing the positions to its right, so its per-position
  best guesses need not read as a left-to-right sequence. DiffuSpec prunes
  each position to its likely candidates and beam-searches a path through
  them, scoring each step half by the drafter and half by a 3-gram model.
  For Qwen2.5-32B drafted by Dream-7B, greedy, batch 1, the search added
  0.29× of speedup on its own (2.69× to 2.98×) in the main ablation and
  0.53× in the per-task one, at about 1% of wall-clock. One group, one
  target, and the 3-gram model is fitted on each task's training data.
---
<!-- inactive-ok-file: SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp888ch: When an off-the-shelf diffusion LM drafts under greedy decoding, verify a left-to-right path searched through its per-position candidates with a causal scorer, not its per-position argmax

## What to do

When a pretrained diffusion language model, not aligned to the target,
drafts a block in one pass for [SOTA-227](SOTA-227.md)'s decoding at temperature 0:

1. Keep each draft position's top candidates, pruned to the smallest set
   whose probability mass reaches a threshold (DiffuSpec: 0.8, at most 15
   candidates).
2. Search left to right through those candidates for one path, scoring
   each step by a mix of the drafter's log-probability and a causal
   model's log-probability of the path so far (DiffuSpec: half each, a
   3-gram model, beam width 3).
3. Send that path to the target for verification instead of the sequence
   of per-position argmaxes.

Verify greedily. Under sampling, see the conditions.

## Why

**A bidirectional drafter's positions are filled jointly, not in order.**
An autoregressive drafter conditions each token on the ones to its left;
a diffusion LM filling a masked block in one pass conditions each position
on the prefix and on its guesses for the rest of the block. Its
per-position best guesses can be individually likely and jointly
incoherent read left to right, which is the order the target checks them
in. A causal scorer prefers paths that read as a sequence. That is the
problem DiffuSpec names and the search is its answer ([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md)).

**The search is most of the method's gain over its plain form.**
DiffuSpec drafts for Qwen2.5-32B with Dream-7B unchanged, on one A100, at
batch 1 and temperature 0. In its ablation (Table 2), the plain drafter
accepts 6.05 tokens per round at 2.69×; path search alone raises that to
6.95 at 2.98×; adaptive draft length alone to 6.43 at 2.73×; both to 6.99
at 3.08×. The appendix repeats the ablation per task (Table 4) and its rows
average, by the record's arithmetic, to 2.43× plain and 2.97× with search
alone ([NOTE-tmp11u8c](../notes.d/NOTE-tmp11u8c.md)), with the search ahead in all six tasks with and
without adaptive length. The two tables disagree on every component's size
and agree on its sign.

**It costs almost nothing.** A round spends about 1.6 s drafting, 2.13 s
verifying and 0.03 s searching (Figure 6), and the paper puts the search at
1.1% of wall-clock (§5.1).

## Conditions

**Exact only at temperature 0.** The drafted path is the output of a beam
search, not a sample from the distribution DiffuSpec puts in the acceptance
ratio, so [SOTA-227](SOTA-227.md)'s guarantee does not carry over under sampling, whatever
the paper's §4.4 says. At temperature 0, greedy verification returns the
target's argmax whatever the draft. The paper runs nothing else.

**The causal scorer is fitted on in-domain data.** The 3-gram model is
trained on "the training split of each dataset" being evaluated, and the
fixed hyperparameters were chosen on the evaluation benchmark ([NOTE-tmp11u8c](../notes.d/NOTE-tmp11u8c.md),
C8). How much of the search's gain survives a generic scorer is unknown.

**One drafter, one target, one run, two inconsistent tables.** Batch 1 on
one A100, a single evaluation per cell with no variance. Dream-7B is
reportedly initialized from Qwen2.5-7B, a relative of the target family,
which may flatter its acceptance.

**It is for the unaligned case.** Diffusion drafters trained or aligned to
the target ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md); SpecDiff-2, [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) verify their drafted
block directly. Whether the search adds anything to them is untested.

**One denoising pass.** DiffuSpec's ten-pass drafter accepted more (7.33
tokens per round) and ran at 0.93×, slower than plain decoding (Figure 7a).
The search was measured with one pass only.

## Source

Li et al. (2025), [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md) — DiffuSpec, the path search and its
ablation.

## Known implementations

-
