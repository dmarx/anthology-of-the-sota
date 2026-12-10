---
status: Active
title: 'SpecDiff-2: Scaling Diffusion Drafter Alignment For Faster Speculative Decoding'
version: 1
tags:
- inference-optimization
- generative-modeling
- adaptation-and-tuning
date: '2026-12-09'
published: '2025-11-01'
arxiv: '2511.00606'
first_author: 'Sandler'
keywords:
- 'speculative-decoding'
- 'diffusion-drafter'
- 'masked-diffusion'
- 'draft-alignment'
- 'streak-distillation'
- 'self-selection-acceptance'
- 'multi-draft'
- 'test-time-compute'
implementations: []
compared_against:
- LIT-376
- LIT-tmpjaeqc
- LIT-tmpxdztf
summary: >-
  Sandler, Christopher et al. (2025), [ARXIV-2511.00606](https://arxiv.org/abs/2511.00606). A 7B masked-diffusion
  model, fine-tuned to the target, drafts 16 or 32 tokens in one denoising
  pass for speculative decoding of Qwen2.5-72B and LLaMA-2-70B. On two A100s
  at an unstated batch, presumably 1, the mean speed-up is 3.93–4.39× against
  EAGLE-2's 2.93–3.52×, from single runs on an unstated number of prompts.
  The drafter is about 7× EAGLE-2's and differently trained, so the
  comparison is not matched. At 13B it loses to EAGLE-2 on LLaMA-2. The
  abstract's "+55%" appears in no table. The +15% credited to multi-draft
  selection is about +6% over the best single-draft temperature in Figure 5.
---
<!-- inactive-ok-file: SOTA-tmpg5n20, SOTA-tmph6mmk, SOTA-tmpifrk2 — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp3f6sn: SpecDiff-2: Scaling Diffusion Drafter Alignment For Faster Speculative Decoding

Sandler, Christopher, Hartvigsen and Fioretto (2025), University of
Virginia, [ARXIV-2511.00606](https://arxiv.org/abs/2511.00606), submitted 1 November 2025, read at v2
(4 November 2025). Marked "work under review". The successor to the same
group's Speculative Diffusion Decoding (arXiv 2408.05636), which put a
diffusion drafter in place of the autoregressive one. This paper's
addition is aligning that drafter to the target.

## Key takeaways

- **The arrangement** (§4, §6): a pretrained masked-diffusion LM drafts
  γ tokens in a single denoising step (T = 1) from the prefix followed by
  γ masks. The drafter is DiffuCoder-7B for the Qwen2.5 targets (γ = 32)
  and DiffuLLaMA-7B ([LIT-381](LIT-381.md)) for the LLaMA-2 targets (γ = 16). Each pair
  shares a tokenizer. More steps made the drafter slower without raising
  acceptance much (Appendix A.2, one figure, unaligned drafter)
- **Streak-distillation** (§5.1, Definition 5.1): fine-tune the drafter
  so that the expected accepted streak, a sum over m of products of
  per-position acceptances, is maximized along verifier-sampled
  continuations, using the verifier's probability of a token as the
  acceptance proxy. The paper's argument against ordinary distillation is
  that a one-step objective only aligns the first position. Figure 2 shows
  later positions accepted about 3.2× as often as under AR-style
  distillation at Qwen2.5-14B, 20k steps each. Appendix A.5 has streak
  distillation raising τ by 65% over the base drafter against DistillSpec's
  48% (Figure 12, Qwen2.5-14B, 40k steps, about 50 GPU-hours each). Both
  are single runs
- **Self-selection** (§5.2, Algorithm 1): one denoising pass gives
  per-position marginals. Sample K joint drafts from them, score all K
  with the verifier in one tree-attention pass, keep the draft with the
  highest expected streak, then verify it
- **A different acceptance rule, and it is lossless.** The deployed rule
  (§5.2, Appendix B.4) accepts a drafted token with the verifier's
  probability p(x). On rejection it resamples from p with that token
  zeroed out. The drafter's probabilities are never used. The paper calls
  this "lossless" but proves only the Leviathan rule (Appendix C.1). The
  record checked it in one line: for any proposed x, a token y ≠ x comes
  out with probability (1 − p(x))·p(y)/(1 − p(x)) = p(y). The output is
  therefore exactly the verifier's distribution, whatever the proposal,
  provided the proposal does not see the acceptance draws. For one sampled
  draft it accepts Σ q·p, never more than the Σ min(p, q) of Leviathan
  et al. The paper does not compare the two rules
- **Speed-up at 70B** (Table 2, wall-clock against plain decoding with
  the same verifier, 2× A100-80GB, verifier temperature 0 and 1). Means
  over three benchmarks for SpecDiff-2 against EAGLE-2:
  - Qwen2.5-72B: 4.29× against 2.94× at temperature 0, and 4.39× against
    2.93× at 1
  - LLaMA-2-70B: 3.93× against 3.48× at 0, and 4.27× against 3.52× at 1
  - The average over these four rows is 4.22× against 3.22×, the "over
    30%" of §7.1
  - Mean τ is 5.49–6.14 against 4.36–4.76
- **At 13–14B it is mixed** (Table 4, one A100). Qwen2.5-14B: 3.98×
  against 2.73× at temperature 0, but that mean includes one HumanEval
  cell at 6.17×, and GPQA is below EAGLE-2 (2.14× against 2.29×). LLaMA-2-13B: 3.22× against
  3.48× and 2.92× against 3.47×, so SpecDiff-2 loses at both
  temperatures. The paper's account is that a 7B drafter is "over 20×
  larger" than EAGLE's at this size, so its latency is no longer
  competitive (Appendix A)
- **The ablation** (Table 3, Math500, Qwen, greedy): unaligned SpecDiff
  3.19× → SpecDiff-2 4.62× at 72B, and 2.51× → 3.65× at 14B. §7.3
  splits the gain as about +30% from streak-distillation and +15% from
  self-selection
- **Self-selection's gain depends on the reference** (Figure 5, read from
  the plot). At drafter temperature 2.0, K = 1 → 8 takes Qwen2.5-72B
  from about 3.98× to 4.61×. But K = 1 at temperature 0.1 is already
  about 4.35×, so the best eight-draft setting beats the best single-draft
  setting by about 6%. At 14B it is about 3.37× → 3.58×, also about 6%.
  §6 says temperature 1.5 is the "consistent middle ground", and Figure 5
  plots no 1.5 curve
- **Distillation cost is small, and the curve is a jump** (Figure 7, read
  from the plot). ≤ 75 GPU-hours for 60k steps. Most of the gain arrives
  by about 5–10k steps, after which the curve flattens: 72B goes 3.15× →
  3.94× by 5k steps and stays at about 3.9–4.2×. The data is at most 32
  verifier completions on each of 128 prompts from GSM8K, Alpaca and
  LiveCodeBench, so at most 4,096, and not one epoch was completed
  (Appendix B.7)
- **Under a wall-clock budget** (§7.2, Figure 6): with a 15 s thinking
  budget on Math500, Qwen2.5-72B scores 0.55 plain, 0.81 with SpecDiff
  and 0.90 with SpecDiff-2. That is the "+63%" (0.90 / 0.55) and the
  "+11%" (0.90 / 0.81). With no budget, outputs are identical by
  construction. This is a consequence of the speed-up, not separate
  evidence
- **Baselines** (§6): SpS with a same-family 7B AR drafter, EAGLE and
  EAGLE-2 from their own implementations, and the unaligned SpecDiff.
  EAGLE-3 is absent because its results "were not reproducible in our
  environment" (footnote 2). Neither Medusa nor an MTP head is compared

## Standing in the anthology

**Filed as the record's first diffusion drafter for speculative decoding,
and as an instance of a lossless acceptance rule that needs no drafter
probabilities.** The paper keeps [LIT-376](LIT-376.md)'s draft-then-verify arrangement.
It runs that paper's rule as its SpS baseline, a 7B AR drafter at mean τ
of 1.70–1.94, and beats its mean speed-up by 2.5–3.2×. It reprints that paper's proof
as Theorem C.1. It then verifies its own drafts under a different rule,
which the paper names but does not prove lossless. The record's check of
that rule is in the takeaways. Read in full: [NOTE-tmp0way2](../notes.d/NOTE-tmp0way2.md).

**What the abstract says that the body does not** ([DP-010](../../docs/design-principles.md#dp-10)). "Improving
tokens-per-second by up to an average of +55% over previous baselines"
matches no number in the paper. The largest mean gains in the tables are
+49.8% over EAGLE-2 (Qwen2.5-72B, temperature 1) and +45.5% over SpecDiff
(Table 3). "Up to 5.5× average speed-up" is one cell: Qwen2.5-72B,
HumanEval, temperature 1, 5.51×. The paper's own cross-setting average is
4.22×. "A new state-of-the-art" does not hold at LLaMA-2-13B, where
EAGLE-2 wins at both temperatures, and it is stated with EAGLE-3 absent.

**The comparison is not matched.** The diffusion drafter is 7B against
EAGLE-2's ∼1B (§7.1), and it is fine-tuned to each verifier on
verifier-generated text. The one same-size AR drafter, SpS, is not
distilled, and its draft length is not reported. The paper names
drafter size as the first of its "two key trends" for the gain. The
comparison that would isolate the diffusion factorization is a 7B AR
drafter given the same alignment budget, and it is not run.

**The out-of-distribution claim conflicts with the appendix.** The paper
says "all tested benchmarks lie outside the training/fine-tuning
distribution" (§6). Appendix B.7 builds the Qwen distillation corpus
from GSM8K, Alpaca and LiveCodeBench prompts. Figure 12's comparison was
distilled "on Math500 prompts", and Math500 is the main evaluation.
Figure 2 is evaluated on Alpaca. Table 2's caption names Math-500,
LiveCodeBench and MT-Bench, while its columns say Math-500, HumanEval and
GPQA. So which code benchmark was run, and whether it overlapped
training, cannot be settled from the paper.

**No variance, no batch.** No run counts, seeds, prompt counts or error
bars are reported. The evaluation script runs one example at a time
(Appendix B.5), and batch size is never stated. Self-selection verifies
up to K × γ = 256 drafted tokens per pass, and the paper calls that
overhead "negligible". That is plausible at batch 1 on a memory-bound
70B model, and it is not measured anywhere else.

Its alignment baseline is DistillSpec ([LIT-tmpjaeqc](LIT-tmpjaeqc.md)), whose distillation it reports beating, and its EAGLE arm is EAGLE ([LIT-tmpxdztf](LIT-tmpxdztf.md)): on Qwen2.5-72B at temperature 0, EAGLE averages 2.24× against SpecDiff-2's 4.29×, with drafters of unmatched size.

Its DistillSpec baseline (Figure 12, +48% τ at Qwen2.5-14B) is [SOTA-tmpifrk2](../practices.d/SOTA-tmpifrk2.md)'s one result from a second group and a larger drafter; its streak objective beating that baseline is that practice's condition for one-pass drafters.

Its streak-distillation is filed as [SOTA-tmpg5n20](../practices.d/SOTA-tmpg5n20.md) and its self-selection as [SOTA-tmph6mmk](../practices.d/SOTA-tmph6mmk.md), both Proposed on single runs read from plots, and its alignment prompts overlapping its benchmarks are one of [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s reporting items.
