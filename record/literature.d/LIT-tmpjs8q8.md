---
status: Active
title: 'DiffuSpec: Unlocking Diffusion Language Models for Speculative Decoding'
version: 1
tags:
- inference-optimization
- generative-modeling
date: '2026-12-09'
published: '2025-09-28'
arxiv: '2510.02358'
first_author: 'Li'
keywords:
- 'speculative-decoding'
- 'diffusion-language-model'
- 'draft-model'
- 'training-free'
- 'causal-consistency-path-search'
- 'adaptive-draft-length'
- 'token-lattice'
implementations: []
extends:
- LIT-376
compared_against:
- LIT-376
- LIT-tmpxdztf
summary: >-
  Li et al. (2025), [ARXIV-2510.02358](https://arxiv.org/abs/2510.02358). Use an off-the-shelf diffusion LM
  (Dream-7B) as the drafter for an autoregressive target (Qwen2.5-32B): one
  forward pass fills a 20–30-token masked block, a beam search with a 3-gram
  model picks a left-to-right path through the per-position candidates, and
  the next block's length follows recent acceptance. On Spec-Bench, one A100,
  batch 1, temperature 0 only: 3.08× mean wall-clock speedup over plain
  greedy decoding against 1.67× for a Qwen2.5-7B autoregressive drafter. Single
  evaluation, no variance. The training-based baselines ran on a different
  target and are the authors' published numbers. The appendix's per-task
  ablation does not average to the main ablation table.
---
<!-- inactive-ok-file: SOTA-tmp888ch — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpjs8q8: DiffuSpec: Unlocking Diffusion Language Models for Speculative Decoding

Li et al. (2025), Tsinghua, SUSTech and OPPO Research, [ARXIV-2510.02358](https://arxiv.org/abs/2510.02358),
submitted 28 September 2025. No code release is named in the paper.

## Key takeaways

- **The drafter is a pretrained diffusion LM, used unchanged** (§4.1,
  §5). Dream-7B drafts for Qwen2.5-32B. It shares Qwen2.5's tokenizer, and
  no drafter or target weights are trained. A block of k masked positions
  is filled in one denoising pass (S = 1) instead of k autoregressive
  passes
- **The per-position argmax is not a good draft** (§4.2, Figure 2). A
  bidirectional model spreads probability across positions, so the top-1
  token at each slot need not read left to right. CPS (causal-consistency
  path search) keeps each position's top candidates up to cumulative mass
  0.8 (at most 15), stops at the first EOS, and runs a beam of 3 scored by
  0.5 × DLM log-probability plus 0.5 × a 3-gram KenLM log-probability. The
  KenLM is fitted on each dataset's training split, so "training-free"
  means no neural training, not nothing fitted
- **Draft length is set by a controller** (§4.3, ADL): the next k is the
  moving average of how far the draft got before its first EOS, plus 10
  tokens when acceptance has kept up, clipped to [20, 30]
- **Headline** (Table 1, Spec-Bench, six tasks): mean speedup 3.08× and
  mean accepted tokens (MAT) 6.99 per round. GSM8K is the best task at
  4.02×, RAG the worst at 2.38×. The autoregressive drafter (SPS,
  Qwen2.5-7B) gets 1.67× at MAT 6.18. The best other training-free method,
  SAMD, gets 2.35×
- **The gain is drafting cost, not acceptance** (Figure 6). Per round,
  DiffuSpec spends 1.6 s drafting, 2.13 s verifying and 0.03 s searching;
  SPS spends 4.1 s drafting and 2.02 s verifying. Acceptance differs by
  0.81 tokens. The paper says its 7B AR drafter is "close to the target's
  capacity", and no smaller AR drafter is tried
- **Ablation** (Table 2): with neither component, 2.69× at MAT 6.05. CPS
  alone adds 0.29× and 0.90 MAT, ADL alone 0.04× and 0.38 MAT, both 0.39×.
  Appendix Table 4's per-task rows do not average to Table 2: the record's
  arithmetic gives 2.43× for the plain variant and 2.57× for ADL only,
  against 2.69× and 2.73×, and every MAT row is 0.2–0.4 higher
- **Fixed draft length is nearly as good** (Table 5): k = 20 or 30 gives
  2.98×, k = 100 gives 2.78× and k = 10 2.74×, against 3.08× for ADL
- **More denoising steps make the drafter too slow** (Figure 7a): S = 10
  raises MAT from 6.99 to 7.33 and drops the speedup to 0.93×, slower than
  plain decoding
- **Setting** (§5, Appendix A): one A100 80GB, batch size 1, greedy
  verification at temperature 0, KV cache on the target. Sampling and
  larger batches are not measured. Quality is said to be "statistically
  indistinguishable from AR-greedy" and no quality number is reported

## Standing in the anthology

**Filed as the record's first off-the-shelf diffusion drafter for an
autoregressive target.** It extends [LIT-376](LIT-376.md): the accept-reject loop,
parallel verification and the residual resample are Leviathan et al.'s, and
DiffuSpec replaces only the drafter, keeping that paper's unbiasedness
argument as its own correctness claim. It is compared against [LIT-376](LIT-376.md)
directly. The SPS row of Table 1 is Leviathan et al.'s algorithm with a
Qwen2.5-7B drafter on the same target and hardware, 1.67× against DiffuSpec's
3.08×. It is the only like-for-like comparison with another drafter in the
paper. Read in full: [NOTE-tmp11u8c](../notes.d/NOTE-tmp11u8c.md).

**The correctness claim does not cover what the method does**
([DP-010](../../docs/design-principles.md#dp-10)). §4.4 says that with the proxy probability of Eq. 6 in the
acceptance ratio "the classical unbiasedness analysis w.r.t. pθ applies".
That analysis needs the drafted tokens to be samples from the q in the
ratio. Here the draft is chosen by a deterministic beam search over DLM and
n-gram scores, and q is a separate left-to-right proxy computed by
re-masking. Under sampling, the output distribution is not shown to be the
target's. Every experiment is at temperature 0, where greedy verification
returns the target's greedy output whatever the drafter does. So the
measured results are exact, and the sampling case is untested and not
covered by the argument given.

**What the abstract omits.** "Approaching training-based methods" compares
Qwen2.5-32B on the authors' A100 with Medusa, Hydra and EAGLE numbers
published on Vicuna-33B. §5.1 calls these "context only" and "not directly
comparable". "A robust alternative to autoregressive drafters" rests on one
autoregressive drafter, at 7B for a 32B target, with its draft length
unreported. Hyperparameters were chosen from sensitivity sweeps on the same
benchmark (§5.3).

Its EAGLE row ([LIT-tmpxdztf](LIT-tmpxdztf.md)) is copied from published Vicuna-33B numbers, 2.76×, which the paper itself calls not directly comparable with its Qwen2.5-32B runs.

Its causal-consistency path search is filed as [SOTA-tmp888ch](../practices.d/SOTA-tmp888ch.md), Proposed and scoped to greedy decoding, on Table 2's ablation and the per-task Table 4 that disagrees with it in size but not in sign.
