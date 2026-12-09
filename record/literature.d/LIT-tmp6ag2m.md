---
status: Active
title: 'Gemma 4 Technical Report'
version: 1
tags:
- model-architecture
- inference-optimization
- attention-techniques
- multimodal-learning
- numerics-and-precision
- representation-and-encoding
date: '2026-12-09'
published: '2026-07-02'
arxiv: '2607.02770'
first_author: 'Gemma Team'
keywords:
- 'open-weights'
- 'per-layer-embeddings'
- 'cross-layer-kv-sharing'
- 'key-value-tying'
- 'p-rope'
- 'local-global-attention'
- 'encoder-free-multimodal'
- 'speculative-decoding'
- 'mtp-drafter'
- 'quantization-aware-training'
- 'thinking-mode'
- 'mixture-of-experts'
implementations:
- Gemma 4
extends:
- LIT-545
- LIT-210
- LIT-tmp8r12e
summary: >-
  Gemma Team, Google DeepMind (2026), [ARXIV-2607.02770](https://arxiv.org/abs/2607.02770). Five open models: dense
  E2B and E4B (2.3B and 4.5B effective, 5B and 8B with per-layer
  embeddings), 12B and 31B, and a 26B MoE with 3.8B active. The 12B drops
  the vision and audio encoders for linear projections of 48×48 patches and
  40ms audio frames. The report lists its efficiency changes (cross-layer KV
  sharing, keys reused as values, p-RoPE, an MTP drafter, QAT) and measures
  none against a model without it. The "up to 37.5%" smaller global KV cache
  is a stated figure, not a measurement. Every quality comparison is the
  whole model against Gemma 3 27B, single evaluations, mostly thinking mode
  against Gemma 3 without it.
---

# LIT-tmp6ag2m: Gemma 4 Technical Report

Gemma Team, Google DeepMind (2026), [ARXIV-2607.02770](https://arxiv.org/abs/2607.02770), v1 submitted 2 July
2026, v2 24 July 2026 (the version read). Contributors are listed
alphabetically. Weights under Apache 2.0. Nine pages of text, then
references, contributors and a two-page appendix of tables.

## Key takeaways

- **The family** (§2, Table 1): dense E2B and E4B, 12B and 31B, and
  26B-A4B, an MoE with 3.8B of 26B active. 262k vocabulary. Pre-norm and
  post-norm RMSNorm with QK-norm. E2B and E4B carry Gemma 3n's per-layer
  embeddings: their embedders are 400M + 2,340M and 670M + 2,820M, which is
  why they are "2.3B and 4.5B effective out of 5B and 8B total". Each model
  ships with a drafter of 76M to 500M
- **Attention layout and positions** (§2): local sliding-window to global
  layers at 5:1, 4:1 in E2B, "following" Gemma 3. The window size is not
  given; Gemma 3's ([LIT-tmp8r12e](LIT-tmp8r12e.md)), which this builds on, was 1,024, with the
  same two RoPE bases. Global layers use p-RoPE with p = 0.25 and base 1M; local layers
  use RoPE with base 10k
- **Two KV savings, on disjoint models** (§2): the global layers of 12B,
  26B-A4B and 31B reuse keys as values ("values = keys"), citing Kayyam et
  al. (2026, [LIT-tmpzewrk](LIT-tmpzewrk.md)), which tests the tying in every layer, without
  RoPE, at 2,048 tokens. E2B and E4B instead share the KV cache across layers, at
  ratios given as 20/35 and 18/42. The record reads the denominators as
  layer counts, since 35 × 256 and 42 × 256 per-layer embedding widths times
  the 262k vocabulary give the two embedder sizes. The paper does not say
  which number is the sharing layers
- **The 37.5%** is attached in §2 to the p-RoPE sentence and in §1 to all
  the optimizations together, "up to". The paper shows no arithmetic. One
  that reproduces it: with values tied to keys, only the rotated quarter of
  each key needs a separate unrotated copy for use as a value, so a global
  layer stores 1.25 vectors per token instead of 2. That reconstruction is
  the record's
- **Encoder-free 12B** (§2.3): trained from scratch. Vision is one 35M
  linear map of 48×48×3 patches plus 2D coordinate embeddings and a
  LayerNorm, replacing a 550M ViT. Audio is a linear map of raw 640-sample
  (40ms at 16kHz) frames, replacing a 305M conformer. No encoder-equipped
  12B is trained for comparison
- **MTP drafter** (§2.6, Figure 1): a 4-layer Transformer (three local, one
  global) with its own embedder, fed the main model's last-layer activation
  and the token embedding, cross-attending to the main model's KV cache. The
  paper credits this with removing an MTP prefill and supporting any draft
  length. E2B and E4B drafters predict over 4,096 token clusters instead of
  262k entries, at "a similar acceptance rate". No acceptance rate or
  speedup is reported anywhere
- **QAT** (§2.5, Table 3): weights quantized for mobile (int2/int4 weights,
  int8 activations) and Q4_0. Table 3 gives memory only, in units it calls
  Gb: 31B from 64.0 to 19.2, E2B from 4.6 to 0.8, with an int8 KV cache at
  32k adding 0.05 to 1.10. E2B's and E4B's bf16 figures are twice their
  effective counts, so they leave out the per-layer embedding table. No quality number for any quantized model. The encoders are
  quantized too: the 150M vision encoder to W8A8 (400 MB to 200 MB, 44%
  lower latency than Gemma 3n "on newer hardware"), and the audio encoder
  to 390 MB → 87 MB, a figure that also includes cutting it from 680M to
  305M parameters
- **Results** (Tables 4–9, single evaluations, IT models): 31B against
  Gemma 3 27B, MMLU Pro 85.2 against 67.6, AIME 2026 89.2 against 20.8,
  RULER 128k 96.4 against 66.0, MRCR v2 8-needle at 128k 66.4 against 13.5.
  Arena Text Elo 1451 ± 8 (rank 43) for 31B and 1438 ± 8 for 26B-A4B,
  against 1366 for Gemma 3 27B
- **Not reported**: pretraining token counts, learning rates, the number of
  KV heads, the window size, the MoE's expert configuration, whether
  distillation is used, or anything about post-training beyond data
  filtering and the thinking format

## Standing in the anthology

**Filed as a model report: adoption, with almost no measurement**
([DP-005](../../docs/design-principles.md#dp-5)). Every architectural and training change it introduces is
described and none is ablated. Each quality number compares a whole Gemma 4
model with Gemma 3 27B, trained on different data, with a different
recipe, usually in thinking mode against non-thinking. The memory numbers
are measured footprints, not comparisons with a model lacking the change.
The paper is evidence of what Google DeepMind chose to ship in mid-2026.

**It carries forward Gemma 3n's per-layer embeddings ([LIT-545](LIT-545.md))** in E2B and
E4B, "as in Gemma 3n", with embedder sizes that match that design's
arithmetic. That is the sense in which it extends [LIT-545](LIT-545.md). It is still not
an ablation of them: the report gives the parameter split and no
comparison. It says nothing about MatFormer nesting ([LIT-546](LIT-546.md)), so it is no
evidence that Gemma 4 E4B contains a trained E2B as Gemma 3n's did.

**It ships p-RoPE ([LIT-210](LIT-210.md)) at 31B**, on every global layer at
p = 0.25, which is the other sense in which it extends the record. [LIT-210](LIT-210.md)
measured p-RoPE at 2B and proposed it as a substitute for raising the
RoPE base. Gemma 4 does both: it truncates to a quarter of the frequencies
*and* keeps the global base at 1M. Three of [LIT-210](LIT-210.md)'s authors are Gemma 4
contributors, so this is adoption by the originating group's organization.

**What the abstract and conclusion say that the body does not**
([DP-010](../../docs/design-principles.md#dp-10)). The conclusion credits "better local-to-global attention
ratios", and §2 says the ratio follows Gemma 3. It says "compute efficiency
via QAT and memory efficiency via MTP drafters", the reverse of the
introduction and of what each does. §4.2 says E2B "roughly matches Gemma 3
27B" with "10x less parameters". Thinking-mode E2B against non-thinking
Gemma 3 is behind on MMLU Pro (60.0 against 67.6), MMMLU and Tau2 airline,
and ahead on AIME and LiveCodeBench. Its all-in size is 5B, a factor of
five. It also says E4B equals or beats Gemma 3 27B "on all" vision evals,
and E4B is below on InfographicVQA (70.0 against 70.6). It says E4B beats
Gemma 3 27B on long context, and E4B is below on MTOB eng→kgv (37.8 against
41.0).

**The underreported result is in the appendix.** At a 280-token image
budget (Table 12) against 1,120 (Table 6), the encoder-free 12B loses 29.7
points of InfographicVQA (88.4 → 58.7), where the encoder models lose 9.2
to 19.3. Its OmniDocBench edit distance goes from 0.164 to 0.408, worse
than E4B's 0.307. An encoder model's soft token pools 3 × 3 patches of 16
pixels, the same 48 pixels as the 12B's patch, so if the 12B's budget
counts its patches the comparison holds pixels fixed. The report does not
discuss it. Read in full: [NOTE-tmp0u60d](../notes.d/NOTE-tmp0u60d.md).
