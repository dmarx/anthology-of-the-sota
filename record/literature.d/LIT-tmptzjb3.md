---
status: Active
title: 'EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees'
version: 1
tags:
- inference-optimization
date: '2026-12-09'
published: '2024-06-24'
arxiv: '2406.16858'
first_author: 'Li'
keywords:
- 'speculative-sampling'
- 'speculative-decoding'
- 'dynamic-draft-tree'
- 'draft-tree'
- 'tree-attention'
- 'draft-model-calibration'
- 'acceptance-rate'
- 'training-free'
implementations:
- github.com/SafeAILab/EAGLE
extends:
- LIT-376
- LIT-375
compared_against:
- LIT-376
- LIT-375
summary: >-
  Li et al. (2024), [ARXIV-2406.16858](https://arxiv.org/abs/2406.16858). EAGLE's drafter, unchanged and not
  retrained, builds a different draft tree for each context. It expands and
  keeps the nodes whose product of draft confidences along the path is
  highest, because on Vicuna 7B that confidence tracks the acceptance rate.
  Against EAGLE on the same devices, MT-bench speedup rises 16–39% at
  temperature 0 and 43–64% at temperature 1. EAGLE-2 verifies a 48–60-token
  tree whose budget is not matched to EAGLE's. Hardware, batch size and
  number of runs are not stated, and losslessness at temperature 1 is
  asserted, not shown.
---
<!-- inactive-ok-file: SOTA-tmpbhwv4, SOTA-tmpdco7u — Proposed/Superseded; cited as related work, its status noted where it bears -->

# LIT-tmptzjb3: EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees

Li, Wei, Zhang and Zhang (2024), Peking University, Microsoft Research,
Waterloo and the Vector Institute, [ARXIV-2406.16858](https://arxiv.org/abs/2406.16858), submitted 24 June
2024, read at v2 (30 June 2024). Code in the EAGLE repository. The second
paper of the EAGLE line: EAGLE (arXiv 2401.15077, filed concurrently)
built the drafter, this paper changes only how the drafter's output is
arranged into a tree, and EAGLE-3 ([LIT-185](LIT-185.md)) later changes the drafter and
uses this paper as its baseline.

## Key takeaways

- **The change is to the tree, not the drafter** (§4). EAGLE drafts a tree
  of the same shape in every context. EAGLE-2 keeps EAGLE's draft model,
  its training and the verification stage, and decides the shape per
  context. Each node gets a *value*: the product of the drafter's
  confidences along its path from the root, an estimate of the chance the
  node is accepted. Each drafting step expands the top-k nodes of the last
  layer by value. At the end, all drafted nodes are reranked and the top m
  by value go to the target as one tree with a tree attention mask. No
  extra model is trained
- **Why it can work** (§3, one target, one dataset). On Vicuna 7B and
  Alpaca, acceptance varies widely at a fixed tree position (Figure 5),
  and the drafter is well calibrated (Figure 6): tokens drafted with
  confidence below 0.05 are accepted about 4% of the time, those above
  0.95 about 98%. Only those two bins are given in the text
- **Settings** (Appendix A): 60, 50 and 48 draft tokens verified per cycle
  for 7–8B, 13B and 70B targets, tree depth 6, top 10 nodes expanded per
  step. The size of the static tree EAGLE is run with is not given, so the
  comparison is not matched on the number of tokens verified
- **Against EAGLE, MT-bench** (Figures 1–2, Tables 1–2, wall-clock speedup
  over HF Transformers decoding). Temperature 0: Vicuna 7B 3.62× against
  2.90×, Vicuna 13B 4.26× against 3.07×, LLaMA2-Chat 7B 3.43× against
  2.78×, 13B 4.21× against 3.03×, 70B 3.51× against 3.01×, LLaMA3-Instruct
  8B 3.46× against 2.72×, 70B 3.29× against 2.83×. That is +16% to +39%,
  smallest at 70B. Temperature 1, four models: 3.05–3.92× against
  2.13–2.68×, +43% to +64%. EAGLE loses more speed under sampling than
  EAGLE-2 does
- **Across six tasks** (Table 1, 7B and 13B only): EAGLE-2 is fastest in
  every cell, 2.76–5.00× at temperature 0 and 2.48–4.58× at 1, with τ of
  3.74–5.52 tokens per cycle. HumanEval is highest. Natural Questions and
  CNN/DM are lowest for every drafter trained on SFT data (EAGLE, EAGLE-2,
  Medusa, Hydra). §5.1 says the Vicuna-68M drafter, trained on pretraining
  data too, "does not show this reduction", and reads the gap as one of
  drafter training data. The table bears that out for CNN/DM only: the
  68M drafter's lowest τ is also on Natural Questions (1.88 at 13B, 2.16
  at 7B). No experiment tests the training-data reading
- **Ablation** (Table 3, Vicuna 7B, temperature 0, MT-bench and GSM8K):
  ranking by confidence alone with no reranking 2.81× and 2.85×; value
  without reranking 3.48× and 3.50×; reranking without value 3.21× and
  2.93×; both 3.62× and 3.63×. Value-based expansion carries most of the
  gain. The arm with neither (2.81×, τ 3.92) is no faster than EAGLE's
  static tree in Table 1 (2.90×, τ 3.94)
- **Other baselines** (Table 1, temperature 0 only): Medusa 1.76–2.07× mean,
  Hydra 2.55–2.69×, Lookahead 1.56–1.58×, PLD 1.33–1.70×, standard
  speculative sampling with Vicuna-68M 1.76–1.88×. Medusa and Hydra are
  left out at temperature 1 because their acceptance is relaxed there and
  not lossless
- **What is not reported**: the GPU, the batch size (Spec-Bench is used,
  §5), the generation length, the number of runs or any variance, the size
  of EAGLE's drafter and of its static tree, and any check of output
  quality. Quality is not evaluated because the method is lossless by
  construction (§5)

## Standing in the anthology

**Filed as the middle of the EAGLE line, and as the baseline later
drafter papers measure against.** It extends [LIT-376](LIT-376.md) and [LIT-375](LIT-375.md): §2.1
restates their draft-then-verify loop and accept-reject rule and says
both EAGLE and EAGLE-2 "apply this framework". What it adds is a draft
that is a context-dependent tree, not a chain. It is also measured against
them: its "SpS" baseline is that standard speculative sampling, run through
Hugging Face assisted generation with Vicuna-68M as the drafter, and it
reaches 1.76–1.88× mean speedup at temperature 0 against EAGLE-2's
3.39–4.04×. EAGLE-3 ([LIT-185](LIT-185.md)) reports "about 1.4×" over this paper's
method. SpecDiff ([LIT-tmpltvjx](LIT-tmpltvjx.md)) loses to it at Vicuna 33B (2.61× against
3.03×), and SpecDiff-2 ([LIT-tmp3f6sn](LIT-tmp3f6sn.md)) beats it at 70B with a drafter about
seven times larger. Read in full: [NOTE-tmpjr1uy](../notes.d/NOTE-tmpjr1uy.md).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "3.05x–4.26x" is the MT-bench
range of Figures 1 and 2, the 70B and LLaMA3 targets included. Across all six tasks
the range is 2.48–5.00×, and the introduction says "2.5x–5x". "20%–40%
faster than EAGLE-1" fits temperature 0 at 7B–13B. At temperature 1 the
margin is 43–64%, and at 70B it is 16–17%. Neither figure is matched on
tree budget, and no run count or hardware is given for any of them.

**The lossless claim is a claim at temperature 1.** The text calls
EAGLE-2 lossless "provably" (§1) and cites Leviathan et al.'s proof for a
chain of sampled tokens (§2.1). EAGLE-2's tree holds the top nodes by
value, which is a deterministic selection, not a sample from the drafter.
The rule that verifies such a tree under sampling is not stated in this
paper; it is inherited from EAGLE. No quality check is run.

**It moves [SOTA-227](../practices.d/SOTA-227.md)'s "fixed gamma" condition.** That practice says a
fixed draft length leaves something on the table, and its only measurement
of an adaptive draft is a diffusion drafter at batch 1. This paper is a
second and larger one: a per-context draft shape over a fixed drafter. The
ablation puts most of the gain on ranking by path value.

[SOTA-tmpbhwv4](../practices.d/SOTA-tmpbhwv4.md) files this paper's dynamic tree as a practice, and carries the Table 3 ablation (+24% from ranking by path value, on one 7B target) as its controlled number rather than the budget-unmatched 16–39%. Its Table 1 run of Medusa's released heads, 1.76–2.07× against EAGLE's 2.78–2.95× on the same devices, is the outside comparison on which [SOTA-tmpdco7u](../practices.d/SOTA-tmpdco7u.md) is retired.

Its headline over a static tree of unstated size is one of [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s reasons to report the tokens verified per cycle beside any speedup.
