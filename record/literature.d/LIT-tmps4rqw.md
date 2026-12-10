---
status: Active
title: 'TiDAR: Think in Diffusion, Talk in Autoregression'
version: 1
tags:
- inference-optimization
- generative-modeling
- model-architecture
- few-step-generation
- attention-techniques
- systems-optimization
- adaptation-and-tuning
date: '2026-12-09'
published: '2025-11-12'
arxiv: '2511.08923'
first_author: 'Liu'
keywords:
- 'hybrid-diffusion-autoregressive'
- 'self-speculative-decoding'
- 'one-step-diffusion-drafting'
- 'block-diffusion'
- 'structured-attention-mask'
- 'free-token-slots'
- 'exact-kv-cache'
- 'continual-pretraining'
- 'parallel-decoding'
implementations: []
compared_against:
- LIT-185
- LIT-217
- LIT-182
- LIT-406
summary: >-
  Liu, Dong et al., NVIDIA (2025), [ARXIV-2511.08923](https://arxiv.org/abs/2511.08923). One model, continually
  pretrained from Qwen with a causal next-token loss and a fully masked
  one-step diffusion loss, drafts the next block by diffusion and checks the
  previous block against its own causal head in the same forward pass. At
  batch 1 on one H100, in native PyTorch, it reports 4.71× the tokens per
  second of Qwen2.5 1.5B and 5.91× of Qwen3 8B. It is not exact: tokens are
  accepted by argmax match, optionally on diffusion-mixed logits, and the
  paper concedes that only speculative decoding guarantees the base model's
  output. At 8B it trails Qwen3 8B on the generative average, 65.31 against
  68.09. Single runs, data undisclosed, no measurement above batch 1.
---
<!-- inactive-ok-file: SOTA-157, SOTA-tmpkb1hi, SOTA-tmplzudb — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmps4rqw: TiDAR: Think in Diffusion, Talk in Autoregression

Jingyu Liu and Xin Dong (equal contribution) et al., NVIDIA (2025),
[ARXIV-2511.08923](https://arxiv.org/abs/2511.08923), submitted 12 November 2025. No code or weights are named
in the paper.

## Key takeaways

- **The design** (§3.1–3.2, Figures 2 and 3): every forward pass carries
  three sections. The prefix, from an exact KV cache. The block drafted on
  the previous step, read with causal attention, which gives next-token
  logits for checking it. And, for every possible accepted prefix of that
  block, a block of mask tokens read bidirectionally, which pre-drafts the
  next block in one diffusion step. The proposal matching the accepted
  length is kept and the rest discarded. At block length b the pass carries
  b·(1 + b) query tokens, 272 at b = 16
- **The bet is the "free token slots"** (§1, Figure 1): at batch 1,
  forward latency stays roughly flat as tokens are added, until the pass
  turns compute-bound. Shown by one profile, Qwen3-32B on an H100 with
  FlashAttention-2, at three prefix lengths
- **Training** (§3.1, §3.3, §4.1): the input is doubled, with a copy of the
  sequence that is all mask tokens. The clean half gets the next-token
  loss under a causal mask, the masked half a diffusion loss on every
  position, the two weighted equally (α = 1). Continual pretraining from
  Qwen2.5 1.5B for 50B tokens (block 4, 8 and 16) and from Qwen3 8B for
  150B tokens (block 16), 2M-token batches, 4,096 context, learning rate
  1e-5 to 3e-6. The data is not described
- **Acceptance is greedy match, not the accept-reject rule** (§3.2, §4.4.3):
  a drafted token is kept if it equals argmax over β·AR logits + (1 − β)·
  diffusion logits. "Trust AR" is β = 1, "Trust Diff" is β = 0. The paper
  calls this rejection sampling. It reports no sampling temperature
- **Speed** (§4.3, Figure 4, batch 1, one H100, native PyTorch with Flex
  Attention): 4.71× the tokens per second of Qwen2.5 1.5B at 7.45 tokens per
  forward, and 5.91× of Qwen3 8B at 8.25. The 8B figure is averaged over
  five of six tasks. Against public EAGLE-3 draft weights for **Qwen3 8B
  Instruct**, there being none for the base model, TiDAR has more tokens
  per forward: about 8.4 against 3.5 and 4.4 on the average
- **Quality at 1.5B** (Table 2): generative average 44.03 against Qwen2.5
  1.5B's 41.64 and a same-recipe Block Diffusion's 38.41. Likelihood
  average (Table 3) 64.43 against 65.16. Against an AR model continued on
  the same recipe, which is the controlled arm, TiDAR is below: §4.4.1
  notes "the remaining quality gap from the fine-tuned AR models", with
  values only in Figure 5
- **Quality at 8B** (Table 2): 63.90 (Trust AR) and 65.31 (Trust Diff)
  against Qwen3 8B at 68.09. HumanEval 57.93 against 64.63. Likelihood
  75.40 against 74.25. LLaDA 8B (41.78) and Dream 7B (58.74) are published
  checkpoints, and the Block Diffusion arm at this scale is 4B (60.27)
- **Ablations, 1.5B, one run each**: full masking beats random masking at
  draft 4 (48.42 against 45.45) and 8 (48.94 against 45.68) (Table 5). On
  the same model, TiDAR's draft-and-check decoding at 3.47 tokens per
  forward beats one-token-per-step left-to-right diffusion decoding on
  HumanEval, MBPP and GSM8K, and confidence-threshold decoding at every
  threshold (Table 4). β barely moves the average (Figure 6)

## Standing in the anthology

**Filed as the record's first hybrid that drafts by diffusion and verifies
autoregressively inside one model.** It is not an instance of [SOTA-227](../practices.d/SOTA-227.md).
That practice's content is that the output is exactly the target's, and
here there is no separate target. The model checks its own drafts by
argmax match, and with β < 1 the check is partly against its own diffusion
logits. The authors say so: speculative decoding "is able to guarantee
exactly the same output as the base model" and the two "should be utilized
with different purposes" (§4.3). The base model is not the model being
served, either. It was continually pretrained on 50B or 150B undisclosed
tokens and comes out worse than Qwen3 8B at 8B.

**The EAGLE-3 comparison is not matched** ([DP-010](../../docs/design-principles.md#dp-10)). TiDAR is measured
against the EAGLE-3 method of [LIT-185](LIT-185.md) through two third-party sets of
public draft weights, on Qwen3 8B *Instruct*, because none exist for the
base model TiDAR started from. The drafts were not retrained, the target
and its quality differ, and the serving stack for EAGLE-3 is not described.
"For the first time ... diffusion models can surpass the efficiency gains
over speculative decoding" rests on that comparison. Its outside reading
of public EAGLE-3 weights is still worth keeping, as point labels on
Figure 4: about 3.3 to 4.5 tokens per target forward on few-shot code and
math prompts. Those count target passes only, and the paper's point is
that EAGLE-3's sequential drafting turns them into less wall-clock gain
than TiDAR's single pass does. The wall-clock speedups of the EAGLE-3
points are plotted and not stated.

**What the abstract compresses.** "First architecture to close the quality
gap with AR models" stands against 65.31 against 68.09 at 8B, which the
body calls "minimal loss". The introduction's "lossless" at 1.5B is
against Qwen2.5 1.5B as released. Against the same base continued on the
same recipe as AR, §4.4.1 concedes a gap. All speed is at batch 1, and
§5's claim that large batches still work is not measured. "No
hyperparameters to tune during inference" (§3.3) sits beside β and the
block length, both of which the paper varies.

**Against diffusion LMs.** It reports LLaDA ([LIT-217](LIT-217.md)) at 41.78 on the
generative average and 68.06 on likelihood, against TiDAR 8B's 65.31 and
75.40. Those are published checkpoints with different training, scored by
Monte Carlo likelihood against TiDAR's exact causal likelihood, so they
compare models, not factorizations. The comparison that holds training
fixed is the Block Diffusion arm at 1.5B, and there the order is AR
continued on the same recipe, then TiDAR, then Block Diffusion. It bears
on [SOTA-157](../practices.d/SOTA-157.md) as a conversion result, not a from-scratch one.

**The AR baselines are Qwen2.5 ([LIT-406](LIT-406.md)) and Qwen3 ([LIT-182](LIT-182.md))**, the models
TiDAR is initialized from. Every speedup is a ratio against them in the
same PyTorch stack, and every quality comparison sets the converted model
beside its own unconverted base. Read in full: [NOTE-tmp0hfr4](../notes.d/NOTE-tmp0hfr4.md).

[SOTA-tmpkb1hi](../practices.d/SOTA-tmpkb1hi.md) files R1, the conversion itself, from its batch-1 speedups (Figure 4), its quality against the base and the same-recipe arms (Table 2, §4.4.1) and the full-mask ablation (Table 5), and states that the served model and its output distribution change. [SOTA-tmplzudb](../practices.d/SOTA-tmplzudb.md) takes its same-recipe Block Diffusion arm at 1.5B (38.41 against the Qwen2.5 base's 41.64, Table 2) as a second group's evidence that block diffusion falls short of autoregression.

Its §4.3 conversion of tokens per forward pass into tokens per second, at a rate it says differs by design between decoders, is one of [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s reasons to report speed in wall-clock units.
