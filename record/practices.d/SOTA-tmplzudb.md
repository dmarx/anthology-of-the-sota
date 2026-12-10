---
status: Proposed
promote_when: >-
  A second group training block-diffusion LMs at several block sizes above
  1B parameters, against an autoregressive model and a full-sequence
  diffusion model on the same data and tokens, each with its own
  hyperparameter sweep and more than one run, reporting exact or tightly
  bounded likelihood, generation quality and wall-clock sampling time at a
  stated batch. What would not satisfy it: a block-diffusion model compared
  only with full-sequence diffusion, or a further length demonstration,
  which says the design works and not what it costs against
  autoregression.
consensus: unreplicated
consensus_note: >-
  The likelihood trend and the length result are one group's
  (LIT-tmpyzx4l, MDLM's group), at 110M, single runs. A second group's
  same-recipe Block Diffusion arm at 1.5B (LIT-tmps4rqw) agrees that it
  falls short of autoregression. Block-diffusion drafters (SOTA-tmpo8yhr)
  and hybrids (LIT-tmps4rqw) build on the block structure, which is
  adoption of the design for drafting, not a test of it as a generator.
title: 'If a diffusion LM must generate variable-length output or reuse a KV cache, make it autoregressive over blocks with masked diffusion inside each, and expect likelihood to improve as blocks shrink without reaching autoregression'
version: 1
tags:
- generative-modeling
- model-architecture
- attention-techniques
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmpyzx4l (Block Diffusion) measures likelihood at three block sizes
# against MDLM, SEDD and AR (Tables 3, 4), generation length (Table 6) and
# generative perplexity (Table 7).
# LIT-tmps4rqw (TiDAR) runs a same-recipe Block Diffusion arm from Qwen2.5
# 1.5B, a second group's measurement of the gap to autoregression.
- LIT-tmpyzx4l
- LIT-tmps4rqw
introduced_by:
# Block Diffusion (2025) first stated masked block diffusion with a
# likelihood. Semi-autoregressive Gaussian diffusion (SSD-LM) preceded it
# and is not in the record.
- LIT-tmpyzx4l
implementations:
- kuleshov-group/bd3lms
summary: >-
  Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md). Factorize autoregressively over
  blocks and run masked diffusion within each, with a block-causal mask, so
  finished blocks are cached and the model generates past its training
  length. At 110M the likelihood bound improves as blocks shrink, LM1B
  ≤30.60 → ≤28.23 from block 16 to 4 against MDLM's ≤31.78, and never
  reaches autoregression's 22.83. No sampling speed is measured, and every
  sample used one network call per token. Single runs.
---
<!-- inactive-ok-file: SOTA-157, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmplzudb: If a diffusion LM must generate variable-length output or reuse a KV cache, make it autoregressive over blocks with masked diffusion inside each, and expect likelihood to improve as blocks shrink without reaching autoregression

## What to do

When you want a diffusion language model, but full-sequence diffusion's
fixed output length or its lack of a reusable cache rules it out:

1. Split the sequence into blocks of L′ tokens. Factorize
   autoregressively over blocks, and model each block given the earlier
   ones by masked diffusion, all in one transformer under a block-causal
   mask.
2. Generate block by block. Denoise the current block conditioned on the
   cached keys and values of the finished ones, then run it once more to
   append its own to the cache, and stop at an end-of-sequence token.
3. Choose L′ for the task. Smaller blocks gave better likelihood and
   samples; larger blocks keep more of what diffusion offers within a
   block.

Do not choose it to beat an autoregressive model on likelihood, and do not
expect it to be faster without measuring.

## Why

**It removes the two costs that stop a diffusion LM being served like an
autoregressive one.** Finished blocks never change, so their keys and
values are cached exactly, and generation continues block by block to any
length. Block Diffusion ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md), Table 6) generated a median of 798
tokens and a maximum of 9,982 at block 16 from a model trained at 1,024,
where SEDD is fixed at 1,024. A sample stopped at an end-of-sequence token
or when its entropy collapsed, and which rule ended each is not reported.

**Likelihood improves as the blocks shrink.** At 110M parameters, LM1B at
65B tokens: ≤30.60, ≤29.83 and ≤28.23 perplexity at blocks 16, 8 and 4,
against MDLM ≤31.78, SEDD ≤32.68 and autoregression 22.83. OpenWebText at
524B tokens: ≤22.27, ≤21.68 and ≤20.73 against MDLM ≤22.98, SEDD ≤24.10 and
autoregression 17.54 ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md), Tables 3 and 4). Generative perplexity
under GPT2-Large at 1,024 tokens was 25.7 at block 4, against 46.8 for
MDLM and 14.1 for autoregression (Table 7).

**It does not reach autoregression, and a second group agrees.** Every
in-distribution number above favours the autoregressive model. TiDAR
([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Table 2) continued Qwen2.5 1.5B on 50B tokens as a Block
Diffusion model, and it scored 38.41 on a coding-and-math generative
average against 41.64 for the Qwen2.5 base it started from and 44.03 for
TiDAR's hybrid on the same recipe.

## Conditions

**Part of the trend is the bound.** The diffusion numbers are upper bounds
and Block Diffusion's Suppl. B.5 shows the bound itself tightens as blocks
shrink, so some of the improvement is a better measurement rather than a
better model; the paper does not separate the two.

**No speed is measured.** The abstract's faster inference through caching
and parallel sampling has no number behind it. Every sampled model in
Table 7 except SSD-LM used one network call per token, the same as
autoregression, and no sampling time or batch size is reported. The
authors concede that block diffusion "may face the same speed and
controllability constraints as AR especially when blocks are small" (§7).

**110M, short contexts, one group, single runs.** LM1B at 128 tokens and
OpenWebText at 1,024, every model pretrained as full-sequence diffusion
before fine-tuning at its block size. The OpenWebText autoregressive figure
is carried over from MDLM's run with half the optimizer steps. Zero-shot
likelihood is mixed: block 4 beats MDLM on four of seven sets and
autoregression on two (Table 5).

**It gives up most of what diffusion was for.** Blocks are generated left
to right, so infilling across blocks is gone. Whether to train a language
model as a diffusion model at all is [SOTA-157](SOTA-157.md), and this practice is no
evidence for it: moving the model toward autoregression improved it at
every step.

**Its block structure is what diffusion drafters use.** A small
block-diffusion model filling one block in one step beside an unchanged
target is [SOTA-tmpo8yhr](SOTA-tmpo8yhr.md); there the block is a draft to verify, not output.

## Source

Arriola et al. (2025), [LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md) — Block Diffusion. Liu, Dong et al.
(2025), [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md) — TiDAR, the same-recipe arm at 1.5B. The reading is
[NOTE-tmp58w8i](../notes.d/NOTE-tmp58w8i.md).

## Known implementations

- kuleshov-group/bd3lms, the authors' release.
