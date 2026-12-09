---
status: Active
title: 'You Only Cache Once: Decoder-Decoder Architectures for Language Models'
version: 1
tags:
- model-architecture
- attention-techniques
- inference-optimization
- adaptation-and-tuning
- distributed-optimization
date: '2026-12-09'
published: '2024-05-08'
arxiv: '2405.05254'
first_author: 'Sun'
keywords:
- 'decoder-decoder'
- 'you-only-cache-once'
- 'cross-layer-kv-sharing'
- 'cross-attention'
- 'kv-cache'
- 'prefill-early-exit'
- 'gated-retention'
- 'sliding-window-attention'
- 'hybrid-architecture'
- 'long-context'
- 'chunk-parallelism'
implementations:
- github.com/microsoft/unilm/tree/master/YOCO
compared_against:
- LIT-161
summary: >-
  Sun, Dong et al. (2024), [ARXIV-2405.05254](https://arxiv.org/abs/2405.05254). The lower half of the network
  (self-decoder) uses constant-memory attention, gated retention or a
  sliding window. One global KV cache is projected from its output, and
  every upper-half layer (cross-decoder) cross-attends to that one cache.
  Prefill can skip the upper half for all but the last token. Validation
  loss is "comparable" to a Llama-style Transformer from 160M to 13B, with
  one run per size at 10B tokens and 2K context, and the loss values are
  shown only in a plot. No run isolates the sharing from the efficient
  lower half. The 3B, 1.6T-token model has no Transformer trained on the
  same data to compare with. The 9.38x memory and 71.8x prefill figures
  at 1M are profiled against a 3B GQA Transformer on H100, but that
  baseline would need about 116 GB at 1M and the paper does not say how
  its point was obtained. The 80x KV-cache figure at 65B is computed
  from the layer count.
---

# LIT-tmplw6hm: You Only Cache Once: Decoder-Decoder Architectures for Language Models

Sun, Dong, Zhu, Huang, Wang, Ma, Zhang, Wang and Wei (2024), Microsoft
Research and Tsinghua University, [ARXIV-2405.05254](https://arxiv.org/abs/2405.05254), submitted 8 May 2024.
Yutao Sun and Li Dong are equal first authors. The record read arXiv v2
(9 May 2024), the latest version. Code is in Microsoft's unilm repository.

## Key takeaways

- **The layout** (§2, Eqs. 1–3): L layers split at L/2. The lower half,
  the *self-decoder*, uses efficient causal self-attention with a
  constant-size cache. Its output is normalized and projected once, by one
  W_K and one W_V, into a global key-value cache. Each layer of the upper
  half, the *cross-decoder*, has its own query projection and SwiGLU MLP.
  It attends causally to that one cache and has no self-attention of its
  own. The model is still trained and run as a causal language model
- **The cache arithmetic** (§2.3, Table 1): O(N + CL) entries against a
  Transformer's O(NL), where C is the window or state size. That is
  "roughly L times" less global cache. Figure 8's per-token ratios are 24×,
  32×, 40×, 64× and 80× at 1.2B, 6.4B, 13B, 30B and 65B. These are the
  layer counts, so the figure is computed, not measured. No YOCO larger
  than 13B was trained
- **Prefill early exit** (§2.3, Figure 3): the upper half needs only the
  cache, so prefill runs the self-decoder over the prompt and the
  cross-decoder only from the last position on. The paper counts this as
  "at least half prefilling latency reduction". That is an argument from
  layer count. No run separates it from the speed of the lower half's
  linear-time attention
- **Self-decoder choices** (§3): gated retention (gRet), the default, is
  retention with a data-dependent scalar decay per head, γ = sigmoid(XW_γ)^(1/τ),
  computed in parallel, recurrent or chunkwise form. Sliding-window
  attention (SWA) is the other option. Its window is 1,024 in the scaling
  runs
- **Scaling curves** (§4.2, Figure 4, Appendix D): Transformer, YOCO-SWA
  and YOCO-gRet at 160M, 400M, 830M, 1.4B, 2.7B, 6.8B and 13B. All use the
  same data, 10B tokens, 2,048-token sequences and 0.25M-token batches.
  Parameters are matched through the FFN width. Each configuration has one
  run, and the loss values appear only in the plot. YOCO is "comparable",
  and YOCO-gRet is below both others. The SWA window covers half of the
  training sequence
- **Fine-grained perplexity** (Appendix G, Table 8, 160M, 12 layers,
  token count not stated): YOCO-gRet 3.530, YOCO-SWA 3.553, Transformer
  3.564, gRetNet (all layers gated retention) 3.600, hybrid H3 3.591,
  RetNet 3.633, Mamba 3.645. On the associative-recall split (AR-Hit),
  YOCO-gRet scores 1.199 and the Transformer 1.219
- **Short long-context check** (Appendix G.2, Figure 12): the 160M models
  were trained on 2B more tokens at 16,384. On four ZeroSCROLLS tasks,
  answer perplexity falls with input length for YOCO-gRet and the
  Transformer. It stays flat for a 2,048-window sparse Transformer and for
  Mamba. YOCO-SWA is not in this comparison
- **3B model** (§4.1, Table 3, Appendix C): 26 layers, d = 3072, GQA with
  24 query and 8 KV heads, gRet, 4K context, 2.83B non-embedding
  parameters. Trained to 1.6T tokens of a 5T schedule, one run. The
  Harness average is 0.634 at 1T, against 0.619 for OpenLLaMA-3B-v2 and
  0.612 for StableLM-base-alpha-3B-v2. StableLM-3B-4E1T reports only 4 of
  the 8 tasks. On those, at 1.6T, YOCO scores ARC-E 0.733 against 0.688,
  PIQA 0.764 against 0.762, Winogrande 0.631 against 0.627 and SciQ 0.921
  against 0.913. The baselines are other groups' models, with other data
  and tokenizers. No Transformer was trained on YOCO's data
- **1M extension** (§4.3, Appendix E): continued training at 64K, 256K and
  1M, on 6B, 4B and 1.5B tokens, with RoPE θ raised to 640K, 5M and 80M.
  Single-needle retrieval is "near perfect" from 128K to 1M (Figure 5,
  10 trials per cell). Table 4 runs multi-needle at 128K: N = 1, 2, 4, 8
  gives 0.98, 0.98, 0.84 and 0.56. LWM-1M-text (7B) gives 1.00, 0.90,
  0.76, 0.62 and MiniCPM-128K (2.4B) 1.00, 1.00, 0.54, 0.56. No
  Transformer trained on the same data is extended or tested
- **Profiling** (§4.4, Figures 7, 9, 10): the 3B YOCO-gRet against a 3B
  Transformer with GQA, Flash-Decoding and kernel fusion, on H100-80GB,
  generating 1,024 tokens. Memory is 1.95×, 2.32×, 3.01×, 4.16×, 6.39× and
  9.38× lower from 32K to 1M, with 12.4 GB for YOCO at 1M. Prefill is
  2.87×, 5.05×, 8.36×, 15.55×, 30.3× and 71.82× faster, and at 512K takes
  180 s against under 6 s. Throughput is 2.72× to 9.56× higher from 32K to
  512K, and the gain includes larger batches. The self-decoder is gRet
  throughout, so every ratio combines the shared cache with a linear-time
  lower half

## Standing in the anthology

**Filed as the source of the design that DeepSeek-V4.1-Flash
([LIT-tmpqqtcd](LIT-tmpqqtcd.md)) cites for its Causal Encoder-Decoder: compute the global
cache once, from the middle of the network.** Among layer-axis sharing
designs in the record, it shares the most. Cross-Layer Attention
([LIT-tmprbw04](LIT-tmprbw04.md)) shares between adjacent pairs. YOCO lets one cache serve
the whole upper half, 6 to 20 layers in its scaling runs and 13 in the 3B
model. It also changes two things at once, which CLA does not. The lower
half loses its global cache entirely, and the shared cache is not any
layer's own: it is a dedicated projection of the self-decoder's output.

**What is measured and what is computed** ([DP-010](../../docs/design-principles.md#dp-10)). The abstract's "orders
of magnitude" rests on three numbers. Each needs its qualifier:

- The 80× KV saving at 65B is the layer count of a 65B shape. It is not
  a trained or profiled model
- The 71.8× prefill at 1M is measured against a Transformer whose 1M
  memory, 9.38 × 12.4 ≈ 116 GB, exceeds one H100-80GB. The setup does not
  say how that point was obtained. By the record's arithmetic (26
  layers, 8 KV heads of 128, 16-bit), the 3B Transformer's cache alone
  is about 104 KiB per token, over 100 GB at 1M tokens. The point is
  also inconsistent with the 512K point: 180 s / 30.3 ≈ 5.9 s at 512K
  and 300 s / 71.82 ≈ 4.2 s at 1M, so YOCO's prefill would be faster on
  the longer input. The text calls the
  Transformer's growth quadratic, but its plotted times (about 100, 180
  and 300 s at 256K, 512K and 1M) grow roughly linearly
- At 512K, memory is 6.4× lower and throughput 9.6× higher: one order of
  magnitude at most

**The evidence for quality is weaker than its prose.** One run per size, at
10B tokens. Every model from 400M up sees 25 tokens per parameter or
fewer, and the 13B fewer than one. The SWA window covers half of
the 2K training sequence, so YOCO-SWA's scaling curve barely tests a local
self-decoder. The token-scaling result in §4.1 compares other groups'
models with different data, so it says that YOCO-3B is a competent 3B
model, not that YOCO matches a Transformer at 1.6T. §4.2 attributes
YOCO-gRet's lower loss to "hybrid architectures of attention and
retention, whose inductive biases tend to be complementary". It also says
"similar gains" came from interleaving attention and retention at 1:3. No
number is given for either claim. On Table 4 the paper says YOCO-3B-1M
"outperforms" MiniCPM-128K. It does so at N = 4 only. MiniCPM-128K is
higher at N = 1 and N = 2 and equal at N = 8.

**The comparison that would isolate the sharing is missing.** No run sets
YOCO against a model with the same efficient lower half and an upper half
of ordinary self-attention layers, each with its own cache. The split
point is fixed at L/2 and never varied. Appendix G compares against
Mamba ([LIT-161](LIT-161.md)), H3, RetNet and an all-gRet model at 160M. There
YOCO-gRet's perplexity, 3.530, beats the all-gRet model's 3.600, and
Mamba scores 3.645. So putting shared global attention on top of gated
retention helped at that scale. Whether sharing the upper half's cache
costs anything against per-layer caches is not tested.

**Adoption, not evidence** ([DP-005](../../docs/design-principles.md#dp-5)). DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](LIT-tmpqqtcd.md))
adopts the projection and keeps a per-layer sliding window in its
decoder, which YOCO's cross-decoder does not have. It reports no
ablation of it.
