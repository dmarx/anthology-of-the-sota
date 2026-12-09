---
status: Active
title: 'FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU'
version: 1
tags:
- inference-optimization
- systems-optimization
- numerics-and-precision
- distributed-optimization
date: '2026-12-09'
published: '2023-03-13'
arxiv: '2303.06865'
first_author: 'Sheng'
keywords:
- 'offloading'
- 'throughput-oriented-inference'
- 'kv-cache-offloading'
- 'zig-zag-block-schedule'
- 'linear-programming-policy-search'
- 'cpu-attention-delegation'
- 'group-wise-quantization'
- '4-bit-kv-cache'
- 'opt-175b'
- 'single-gpu'
implementations:
- github.com/FMInference/FlexGen
summary: >-
  Sheng, Zheng et al. (Stanford, Berkeley, ETH and others; ICML 2023),
  [ARXIV-2303.06865](https://arxiv.org/abs/2303.06865). Batch generation for a model that does not fit on the
  GPU: hold the KV cache in CPU memory with the weights, and load each layer
  once for a block of GPU batches instead of once per batch. On one 16 GB
  T4 with OPT-175B, 0.69 token/s at block 32×8 against 0.01 for DeepSpeed
  ZeRO-Inference and Accelerate at batch 1–2, and 1.12 token/s with weights
  and KV cache at 4 bits. Inside its own runtime, DeepSpeed's placement and
  schedule give 1.57 against 7.32 token/s on OPT-30B. The 175B figure falls
  to 0.49 with the OS page cache disabled; each block takes over three
  hours.
---

<!-- inactive-ok-file: SOTA-tmpqgh9n — Proposed, filed from this paper in this contribution -->

# LIT-tmpzq3z5: FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU

Sheng, Zheng, Yuan, Li, Ryabinin, Fu, Xie, Chen, Barrett, Gonzalez, Liang,
Ré, Stoica and Zhang (2023) — [ARXIV-2303.06865](https://arxiv.org/abs/2303.06865). ICML 2023 (PMLR 202). The
v2 of 12 June 2023 carries an extended author list compared to the ICML
version. Code at github.com/FMInference/FlexGen.

## Key takeaways

- **The setting** (§1, §3): latency-insensitive batch jobs (benchmarking,
  extraction, data wrangling) on one commodity GPU. Throughput is generated
  tokens over prefill plus decode time. On a T4 (16 GB) with 208 GB of CPU
  DRAM and a 1.5 TB SSD, links of about 12 GB/s (CPU–GPU) and 2 GB/s
  (disk read)
- **The KV cache is the batch-size limit** (§3): OPT-175B's weights are
  325 GB in FP16. At batch 512, prompt 512 and 32 output tokens its KV cache
  is 1.2 TB, 3.8× the weights. The baselines keep cache and activations on
  the GPU, which caps OPT-175B at batch 2
- **The schedule** (§4.2): existing offloaders run one batch through every
  layer for every token ("row-by-row"), so every layer's weights are
  reloaded per batch. FlexGen runs a *block* of GPU batches through a layer
  before moving on (the zig-zag block schedule), so one weight load serves
  the whole block. Weight loading for the next layer, cache and activation
  loading for the next batch, stores for the previous batch and compute are
  overlapped (Algorithm 1)
- **Placement and search** (§4.2–4.3): weights, activations and KV cache
  each get a GPU/CPU/disk split. A linear-programming cost model picks the
  split for each enumerated (block size, GPU batch size). With the KV cache
  on the CPU, attention is computed on the CPU, moving activations rather
  than the cache, an s-fold I/O reduction
- **Headline** (§6.1, Table 2, prompt 512, 32 output tokens): OPT-175B
  0.69 token/s (block 32×8) against 0.01 for DeepSpeed and Accelerate;
  1.12 token/s with 4-bit compression, which fits everything in CPU memory
  and removes the disk. OPT-30B 7.32 and 8.70 against 0.62 and 0.60.
  OPT-6.7B fits on the GPU, and FlexGen ties Accelerate (25.26 against
  25.12)
- **The matched comparison** (§6.1, Table 4): inside FlexGen's runtime,
  DeepSpeed's policy (KV cache on GPU, row-by-row, batch 8) gives 1.57
  token/s on OPT-30B against 7.32. Cutting the 175B block from 32×8 to
  32×1 gives 0.27 against 0.69. Turning off CPU attention costs 30B the
  most (4.03); turning off overlap costs both (5.86, 0.59)
- **Compression** (§5, Table 5): group-wise asymmetric min–max
  quantization, groups of 64, weights along the output channel and the KV
  cache along the hidden dimension, dequantized to FP16 before compute.
  Lambada accuracy 0.758 → 0.756 and WikiText perplexity 10.82 → 10.94 on
  OPT-175B. 3 bits "cannot preserve accuracy"
- **Scaling out** (§6.1, Table 3): with pipeline parallelism over four T4
  machines, OPT-175B decoding throughput goes 0.83 → 3.86 token/s,
  super-linear, while generation throughput, prefill included, goes 0.69 →
  2.33

## Standing in the anthology

**Filed as the source of [SOTA-tmpqgh9n](../practices.d/SOTA-tmpqgh9n.md)**, the first practice in the record
about running a model larger than the accelerator. The serving practices
the record holds, [SOTA-105](../practices.d/SOTA-105.md) and [SOTA-113](../practices.d/SOTA-113.md), assume the weights are resident
and spend recovered memory on concurrent requests. This paper's regime is
the other end: the weights stream in from host memory or disk, so the
thing to amortize is the weight load, and the batch has to be large enough
to pay for it. It quantifies, for this regime, the observation [SOTA-228](../practices.d/SOTA-228.md)
draws from Pope et al. ([LIT-110](LIT-110.md)), whom it cites: at large batch the KV
cache outgrows the weights, here 3.8× at OPT-175B.

**The comparison behind the headline is not matched** ([DP-010](../../docs/design-principles.md#dp-10)). "69×" and
"100×" (112× in §6.1) are against baselines run in FP16 at batch 1–2 whose
throughput Table 2 rounds to 0.01 token/s. Table 19 gives 0.008 and 0.006
for those same baselines at 175B, so the ratios are coarse. The 4-bit
figures also compare compressed FlexGen with uncompressed baselines: §6
says the baselines' own quantization was not enabled. The comparison that
isolates the schedule and placement is the in-runtime ablation (Table 4),
and it is the one [SOTA-tmpqgh9n](../practices.d/SOTA-tmpqgh9n.md) cites.

**What the abstract's "1 token/s" needs.** It is the 4-bit configuration,
1.12 token/s, at a block latency of 4,072 s. Uncompressed, 175B runs
at 0.69 token/s with a block latency of 11,916 s. The appendix (Table 21
caption, Table 24) reports 0.49 for the same policy with the operating
system's page cache disabled, which means part of the "disk" traffic in the
headline was served from DRAM. On a 0.5 GB/s persistent disk it is 0.30.
Throughput runs use dummy weights and same-length synthetic prompts, and
"sometimes" fewer tokens with the throughput projected (§6).

**"Negligible accuracy loss" rests on two metrics.** Lambada accuracy and
WikiText perplexity, on OPT-30B and OPT-175B, with weights and KV cache
compressed together. The KV-cache half is never measured alone, and no
generation task is scored. The appendix says compression helps "only for
large models that need offloading": at 6.7B it lowers throughput in four
of the six settings reported.

**A connection to Engram ([LIT-tmpco7id](LIT-tmpco7id.md)).** That paper prefetches a 100B
n-gram table from host DRAM over PCIe while the first transformer block
runs, at under 3% throughput cost. It is the same overlap Algorithm 1 uses
for weights, made cheap because the addresses depend only on token ids.
Neither ran the other's comparison, so there is no relation to declare.
The two together say host memory is usable whenever the next read
is known one layer ahead.

Read — [NOTE-tmppgo9u](../notes.d/NOTE-tmppgo9u.md).
