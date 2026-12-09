---
status: Proposed
promote_when: >-
  The same model trained with an FP8 and with an FP4 main KV cache, the FP4
  learned by quantization-aware training, compared on long-context retrieval
  and reasoning at the deployed context length, with evaluation variance
  reported. Or a second group shipping an FP4 KV cache and reporting that
  comparison. A report that ships FP4 and states the loss was "marginal"
  does not count, nor does a magnitude bound on the cached values.
title: 'Store the attention KV cache in FP4, learned with quantization-aware training, and keep the small local-window cache at higher precision'
version: 1
tags:
- numerics-and-precision
- inference-optimization
- attention-techniques
date: '2026-12-09'
source:
- LIT-tmpqqtcd
introduced_by:
# The first report in the record to store the main attention cache in FP4.
# DeepSeek-V4 (LIT-139) used FP4 only for the indexer's queries and keys,
# and FP8 for the main cache. No earlier FP4 KV-cache work is in the record.
- LIT-tmpqqtcd
consensus: unreplicated
consensus_note: >-
  One model from one lab, DeepSeek-V4.1-Flash (LIT-tmpqqtcd). Its
  predecessor V4 (LIT-139) stored the main cache in FP8, with BF16 for the
  RoPE dimensions. No other report in the record caches attention KV below
  FP8.
implementations:
- DeepSeek-V4.1-Flash
summary: >-
  DeepSeek-AI (2026), [LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md). V4.1-Flash stores its compressed main KV
  in FP4: E2M1 values with one E4M3 scale per 16 channels, NVFP4 without the
  global scale. It is learned by QAT in post-training and quantized after
  RoPE. That about halves the cache against V4's FP8, in HBM and on SSD.
  The sliding-window cache stays FP8 "due to its sensitivity to
  quantization". The cost is reported as "only marginal performance
  degradation", with no number.
---

<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, the layer-sharing half of the same KV budget, filed from the same paper -->

# SOTA-tmpzl9pt: Store the attention KV cache in FP4, learned with quantization-aware training, and keep the small local-window cache at higher precision

## Source

DeepSeek-AI (2026), [LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md) — DeepSeek-V4.1-Flash, §1, §2.4.4,
§3.2.1.

## The practice

**Cache the main attention KV in FP4, and train the model to expect it.**
[LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md) stores V4.1-Flash's compressed main KV as E2M1 values with an
E4M3 scale per 16 channels, which is NVFP4 with its second-level global
scale dropped. It introduces quantization-aware training for the cache in
post-training, so the model learns under the rounding it will be served
with. Values are dequantized before attention, so the hardware needs no
FP4 matrix multiply. That is why the paper could pick a more accurate format
for the cache than the MXFP4 it keeps for the indexer, where FP4 is used
for arithmetic speed.

**Quantize after RoPE.** Quantizing before RoPE gave "only a marginal
accuracy improvement" in the paper's experiments and would add decode-time
work.

**Keep the local-window cache at FP8.** The 128-token sliding-window KV is
small and bounded, and the paper found it sensitive to quantization. The
saving is in the global cache, which grows with context, so that is the
only one worth taking the risk on.

**Check the range before dropping a scale.** The argument for omitting the
global scale is a bound. The cache's 512-channel latent comes after an
RMSNorm whose largest trained weight is about 1, so its L2 norm is at most
about √512. RoPE preserves that norm, so no channel exceeds about 22.6. The
largest value observed in training was about 10. One E4M3 scale per block
covers up to 448 × 6 = 2688. The bound depends on the normalization in
front of the cache, so it transfers only to architectures that have one.

## What was measured

Storage, and that is measured exactly: FP4 about halves the main cache
against FP8, in HBM and when offloaded to SSD. Together with layer sharing
([SOTA-tmpih9oi](SOTA-tmpih9oi.md)), it brings the global cache to 890 bytes per token.

The quality cost is not shown. [LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md) says FP4 global KV caches cost
"only marginal performance degradation" (§1), and that omitting the global
scale "causes no measurable decrease in accuracy" (§2.4.4). No table or
figure gives either comparison. The model that ships FP4 differs from its
FP8 predecessor in data, size and architecture, so the cross-generation
benchmarks cannot isolate it.

## Conditions

- **QAT, not post-hoc rounding.** The paper's claim is for a model trained
  under the format. Nothing here says a model trained at FP8 can be served
  at FP4 without retraining
- **A normalized cache.** The dynamic-range argument rests on an RMSNorm in
  front of the cached latent. Without one, the second-level scale may be
  needed
- **The win is storage, not compute.** Attention still runs on
  dequantized values. The payoff is capacity: more concurrent long
  contexts in HBM, and a smaller prefix cache on SSD

## What this does not say

**It does not say FP4 is safe for every cache.** The paper keeps the
sliding-window cache at FP8 for a reason it observed and does not quantify.

**It does not compare formats.** "Among the approximately four-bit formats
evaluated" the paper picked E2M1 with an E4M3 scale per 16. The candidates
and their scores are not given.

## Known implementations

- DeepSeek-V4.1-Flash (main KV cache; the sliding-window cache is FP8)
