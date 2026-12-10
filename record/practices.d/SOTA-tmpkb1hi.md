---
status: Proposed
promote_when: >-
  A second group converting an autoregressive model into a draft-and-check
  hybrid of this kind and comparing it, in tokens per second and in quality,
  against the same base continued as an autoregressive model on the same
  tokens and served with a drafter trained on the same data, in an optimized
  serving engine, at batch above 1 and under sampling, with more than one
  run per arm. What would not satisfy it: another hybrid reporting a speedup
  over its own unconverted base in native PyTorch at batch 1, or a quality
  table against the base as released, which is the evidence already here.
consensus: unreplicated
consensus_note: >-
  One group (NVIDIA, LIT-tmps4rqw), single runs, no released code or weights
  named in the paper. No other paper in the record converts a model this
  way. Self-speculation through multi-token-prediction heads (SOTA-162) and
  one-pass diffusion drafters beside an unchanged target (SOTA-tmpo8yhr) are
  different arrangements, not replications.
title: 'Without a separate drafter, convert the model by continual pretraining into a causal-and-diffusion hybrid that drafts and checks in one forward pass, if you can accept that the served model changes'
version: 1
tags:
- inference-optimization
- generative-modeling
- model-architecture
- adaptation-and-tuning
- few-step-generation
- attention-techniques
date: '2026-12-10'
source:
# LIT-tmps4rqw (TiDAR) is the method, its speed at batch 1 (Figure 4), its
# quality against the unconverted base and a same-recipe Block Diffusion arm
# (Table 2), and the full-mask ablation (Table 5).
- LIT-tmps4rqw
introduced_by:
# TiDAR (2025) first stated the hybrid. It credits pre-drafting the next
# block for every accepted length to Apple's multi-token prediction work,
# which is not in the record, and builds its mask on Block Diffusion
# (LIT-tmpyzx4l).
- LIT-tmps4rqw
implementations: []
summary: >-
  Liu, Dong et al. (2025), [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md) — TiDAR. Continually pretrain an
  autoregressive model with a causal next-token loss and a fully masked
  one-step diffusion loss on a doubled sequence. At decoding time each
  forward pass checks the previous block against the causal head and drafts
  the next block by diffusion, for every possible accepted length at once.
  4.71× the tokens per second of Qwen2.5 1.5B and 5.91× of Qwen3 8B at batch
  1 in native PyTorch. It is not lossless: acceptance is argmax match, and
  at 8B the converted model scores 65.31 against Qwen3 8B's 68.09. One
  group, single runs.
---
<!-- inactive-ok-file: SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpkb1hi: Without a separate drafter, convert the model by continual pretraining into a causal-and-diffusion hybrid that drafts and checks in one forward pass, if you can accept that the served model changes

## What to do

When you serve one stream at a time, have no drafter, and are allowed to
replace the model you serve with a retrained one:

1. Continue pretraining the model on a doubled sequence: the clean
   sequence under a causal mask with the next-token loss, and a copy in
   which **every** position is a mask token, attending to the clean prefix
   and bidirectionally within its block, with a diffusion loss on every
   position. Weight the two equally. TiDAR ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) ran this for 50B
   tokens from Qwen2.5 1.5B and 150B tokens from Qwen3 8B, at 4,096
   context and learning rates of 1e-5 down to 3e-6.
2. At decoding time send, in one forward pass, the block drafted on the
   previous step under causal attention, and one block of masks for every
   possible length of accepted prefix. The causal logits check the old
   block; the mask blocks draft the next one in a single diffusion step.
3. Keep the longest prefix of the old block that matches the argmax of the
   (optionally diffusion-mixed) logits, plus one corrected token. Keep the
   mask block that matches the accepted length as the next draft, and the
   exact KV cache of the accepted tokens.

**Say what you have traded.** The model you serve is a new model, and its
acceptance rule is greedy match, not the accept-reject rule of [SOTA-227](SOTA-227.md).
Its output is not the original model's distribution, nor any sampled
distribution, and it has to be evaluated as a new model.

## Why

**The draft costs no forward pass of its own.** At batch 1 a decoding
pass is bound by streaming the weights, so tokens added to it are nearly
free until it turns compute-bound. TiDAR ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) shows that once,
as a latency profile of Qwen3-32B on an H100 (Figure 1), and spends those
slots on drafting and checking together. A separate drafter, whether
autoregressive or one-pass ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)), still adds a serial pass before
each verification; here the verification pass is the drafting pass.

**It is fast at batch 1.** Against its own unconverted bases, in the same
native-PyTorch stack on one H100, TiDAR reaches 4.71× the tokens per
second of Qwen2.5 1.5B at 7.45 tokens per forward, and 5.91× of Qwen3 8B
at 8.25, averaged over generative coding and math tasks ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md),
Figure 4 and Table 2). On the same 1.5B model its draft-and-check decoding
beats one-token-per-step diffusion decoding and confidence-threshold
decoding on HumanEval and MBPP at higher tokens per forward (Table 4).

**Train the diffusion half fully masked.** That is what one-step drafting
sees at inference, and at 1.5B it beat random masking by about three
points of average score at draft lengths 4 and 8 (48.42 against 45.45,
48.94 against 45.68; [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Table 5, one pair of runs).

## Conditions

**It costs quality, and the controlled comparison says so.** At 8B the
converted model scores 65.31 on the generative average against Qwen3 8B's
68.09, and 57.93 against 64.63 on HumanEval ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Table 2). At
1.5B it scores 44.03 against Qwen2.5 1.5B's 41.64, but that base is the
model as released. Against the same base continued as an autoregressive
model on the same 50B tokens, the controlled arm, the paper concedes "the
remaining quality gap from the fine-tuned AR models" (§4.4.1), with values
only in Figure 5. A same-recipe Block Diffusion arm scored 38.41. The
"lossless" in the paper's introduction is against the released base.

**Batch 1 only, in native PyTorch.** Every speed number is at batch 1 on one
H100 without an optimized serving engine, and the authors say every method
would gain from custom kernels. At block 16 a pass carries 272 query
tokens, so the free-slot regime ends sooner than for a chain drafter. That
large batches still work is asserted in §5, not measured.

**Greedy only.** Acceptance is argmax match on a β-weighted mix of the
causal and diffusion logits. No sampling temperature is reported, and no
rule is given that would preserve a sampled distribution.

**The comparison with EAGLE-3 is not matched.** It uses two third-party
EAGLE-3 drafts for Qwen3 8B *Instruct*, there being none for the base
model, with the serving stack undescribed ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), Figure 4). It
shows TiDAR with more tokens per forward (about 8.4 against 3.5 and 4.4)
and says nothing about a drafter trained for the same model on the same
data.

**The training bill is a continual pretraining run.** 50B and 150B tokens
of undisclosed data, on a sequence twice as long as the context, single
runs, no seeds. Long context is deferred.

**When the served model must not change,** use a drafter beside it
instead: [SOTA-227](SOTA-227.md), with a one-pass drafter where the hidden states are
available ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)).

## Source

Liu, Dong et al. (2025), [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md) — TiDAR. The reading is [NOTE-tmp0hfr4](../notes.d/NOTE-tmp0hfr4.md).

## Known implementations

-
