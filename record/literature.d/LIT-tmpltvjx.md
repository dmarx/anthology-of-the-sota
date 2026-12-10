---
status: Active
title: 'Speculative Diffusion Decoding: Accelerating Language Generation through Diffusion'
version: 1
tags:
- inference-optimization
- generative-modeling
- few-step-generation
date: '2026-12-09'
published: '2024-08-10'
arxiv: '2408.05636'
first_author: 'Christopher'
keywords:
- 'speculative-decoding'
- 'draft-model'
- 'discrete-diffusion'
- 'masked-diffusion'
- 'diffusion-drafter'
- 'parallel-drafting'
- 'acceptance-rate'
implementations: []
extends:
- LIT-376
- LIT-375
summary: >-
  Christopher et al. (2024), [ARXIV-2408.05636](https://arxiv.org/abs/2408.05636). Speculative decoding with a
  110M masked-diffusion model (MDLM) as the drafter: it proposes 15–20 tokens
  in 2 denoising passes and the target verifies them under the standard
  accept-reject rule. Greedy decoding only, batch size not stated, 200
  prompts per cell, no variance. Against an autoregressive GPT-2 drafter on
  GPT-2 XL and GPT-Neo 2.7B targets it is 1.22–1.75× faster (7.23× over
  plain decoding at best, on the drafter's own training corpus), helped by
  autoregressive drafting of the first 100 tokens. On Vicuna 33B it is
  slower than EAGLE-2 (2.61× against 3.03×), and the abstract's "1.75x over
  existing speculative decoding approaches" is one cell against the weakest
  baseline.
compared_against:
- LIT-tmpxdztf
---
<!-- inactive-ok-file: SOTA-tmpnz80k — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpltvjx: Speculative Diffusion Decoding: Accelerating Language Generation through Diffusion

Christopher, Bartoldson, Ben-Nun, Cardei, Kailkhura and Fioretto (2024),
[ARXIV-2408.05636](https://arxiv.org/abs/2408.05636), submitted 10 August 2024. Read at v4 (10 February 2025).
University of Virginia and Lawrence Livermore National Laboratory. The
first paper in the record to put a diffusion language model in the
drafter's seat of speculative decoding.

## Key takeaways

- **The method** (§4.1, Algorithm 1): replace the autoregressive drafter of
  [LIT-376](LIT-376.md) and [LIT-375](LIT-375.md) with a discrete diffusion model that denoises all
  `γ` draft positions together in `T` network passes. Verification,
  acceptance and the residual resampling are unchanged. The drafter's cost
  now scales with `T`, not `γ`, so `γ` can be long. The reported runs use
  `T = 2` and `γ` of 15–20 (Table 5), against `γ` of 7–9 for the
  autoregressive drafter
- **The drafter**: the off-the-shelf 110M MDLM ([LIT-702](LIT-702.md)) with the GPT-2
  tokenizer, not fine-tuned, for GPT-2 XL (1.5B) and GPT-Neo (2.7B)
  targets. For Vicuna 33B, a 141M MDLM pretrained from scratch with the
  Llama tokenizer, then distilled on the target's outputs. The cost of
  that pretraining is described only as "substantial computational
  resources and time". The baseline drafter is GPT-2 (86M by the paper's
  count)
- **Against an autoregressive drafter** (Table 2, 1,024 generated tokens,
  greedy, 2×A100, 32-bit): CNN/DM 4.80× against 3.58× (GPT-2 XL) and
  6.63× against 5.45× (GPT-Neo); OpenWebText 5.38× against 3.66× and
  7.23× against 4.12×. The ratios are 1.34, 1.22, 1.47 and 1.75. The text
  says "1.45–1.75×", which the two CNN/DM cells do not meet. The diffusion
  drafter's per-token acceptance is lower in three of the four cells
  (0.87–0.89 against 0.85–0.95); the gain comes from the longer draft
- **The 7.23× is a hybrid, and on home ground.** Table 2's runs draft the
  first 100 tokens with standard speculative decoding before switching to
  diffusion, because the unaligned drafter accepts poorly early on. Without
  that (Table 4), the four cells fall to 3.82×, 5.32×, 4.06× and 6.19×, and
  the CNN/DM GPT-Neo cell is below the autoregressive baseline (5.32×
  against 5.45×). The `γ` also changes between the two tables, so the
  comparison is not a clean ablation. MDLM's released 110M model was
  trained on OpenWebText ([LIT-702](LIT-702.md)), so the best cell is measured on the
  drafter's own training distribution. The paper does not mention this
- **Against the EAGLE line** (Table 3, Vicuna 33B, MT-Bench, 512 tokens,
  16-bit): 2.61× against EAGLE's 2.73× and EAGLE-2's 3.03×, at acceptance
  0.76 against 0.80 and 0.84. The text calls this "70–85%" of their speed;
  the table gives 96% and 86%. The 141M drafter is a seventh the size of
  the 990M EAGLE drafter, of which 0.56B is trainable by EAGLE's own count
([LIT-tmpxdztf](LIT-tmpxdztf.md)); the rest is the target's frozen embedding and head. It uses 34% fewer FLOPs per draft than EAGLE-2 and
  2.75× more than EAGLE. The "Overall Speedup" column, where SpecDiff's
  2.61× appears level with EAGLE-2's 2.60×, sets SpecDiff's MT-Bench figure
  against the baselines' averages over all Spec-Bench tasks
- **A second diffusion drafter does worse** (Table 6, Appendix D): SEDD
  ([LIT-701](LIT-701.md)), fine-tuned on the evaluation data, gives 2.13× and 2.96× on
  OpenWebText, below the autoregressive drafter. Unfine-tuned, its
  acceptance is "below α = 0.2"
- **Greedy only, and the authors name the reason** (§8, Appendix E): the
  diffusion drafter is over-confident, putting near-certain mass on its top
  token, so at temperature above zero `q(x) > p(x)` more often and more
  tokens are rejected. No sampled run is reported. Short generations and
  an unaligned drafter are also named as weak cases
- **The analysis in Appendix A is a bound with an unknown constant.** It
  carries a convergence theorem for probability-flow ODE samplers into a
  lower bound on acceptance as a function of `T`, with a constant `c3` the
  paper calls "computationally intractable" to know. The optimum it
  proposes to compute is not computed. "In our experiments we find that
  the optimal value of T ≤ 5"

## Standing in the anthology

**Filed as the first diffusion drafter in the record, and as an extension of
the speculative-decoding pair.** It extends [LIT-376](LIT-376.md): Algorithm 1 is
Leviathan et al.'s algorithm with the drafting loop replaced, and the
paper's autoregressive baseline is that algorithm with a GPT-2 drafter. It
extends [LIT-375](LIT-375.md) in the same way, since that paper's speculative sampling is
the same accept-reject rule, and the paper names both as the method it
"most closely resembles". What it adds to them is that the draft does not
have to be produced left to right. It uses that to change the drafter's
cost from `γ` passes to `T` passes. The accept-reject rule needs only
per-position probabilities and a shared vocabulary, and the authors had to
pretrain a new MDLM with the Llama tokenizer to meet the second condition.
Read in full: [NOTE-tmpbu9zk](../notes.d/NOTE-tmpbu9zk.md).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Up to 1.75x speedups over
existing speculative decoding approaches" is the single best of four cells
against an unaligned GPT-2 drafter, with autoregressive warm-up, on the
corpus the diffusion drafter was trained on. Against the one modern
baseline it ran, EAGLE-2, SpecDiff is slower. The abstract's "7.2x" is
over plain greedy decoding of a 2.7B model in 32-bit. All of it is
greedy, so the claim that the outputs keep the target's quality holds by
construction and says nothing about sampling. The paper's own limitations
section says sampling is where the drafter's calibration fails.

**Evidence of the arrangement, not of a recommendation over the EAGLE line.**
One group, single measurements over 200 prompts (160 on MT-Bench), targets
of 1.5B, 2.7B and 33B, and a sensitivity study (Figure 2) on one setting.
What it shows is that a non-autoregressive drafter verified by the
standard rule can beat a size-matched autoregressive drafter when
generations are long and greedy.

Its sequence initialization, 100 autoregressively drafted opening tokens, is filed as [SOTA-tmpnz80k](../practices.d/SOTA-tmpnz80k.md), Proposed on the two cells of Tables 2 and 4 that hold the draft length fixed.
