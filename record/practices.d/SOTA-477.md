---
number: 477
status: Proposed
formerly:
- SOTA-tmpqgh9n
promote_when: >-
  A group other than FlexGen's authors runs offloaded batch generation in
  one runtime, on real weights and real variable-length prompts, and
  compares a block schedule with the KV cache in host memory against
  row-by-row with the cache on the GPU, at equal precision and with the OS
  page cache controlled. The block schedule must win at a stated latency
  budget, on a GPU and model family other than a T4 and OPT. Another
  comparison against DeepSpeed's or Accelerate's FP16 defaults does not
  count: that is the unmatched comparison this paper already made.
title: 'For latency-insensitive batch generation with a model larger than the GPU, offload the KV cache as well as the weights and reuse each loaded layer across a block of batches'
version: 1
tags:
- inference-optimization
- systems-optimization
- numerics-and-precision
date: '2026-12-09'
source:
- LIT-885
introduced_by:
- LIT-885
consensus: unassessed
consensus_note: >-
  One group's system, and the only in-runtime comparison is that group's.
  Whether later offloading engines adopted the block schedule and host-side
  KV cache has not been assessed here.
implementations:
- FlexGen
summary: >-
  Sheng, Zheng et al. (2023), [LIT-885](../literature.d/LIT-885.md). When the weights must stream in
  from CPU memory or disk, the batch is what amortizes each weight load, and
  a GPU-resident KV cache is what caps it. In one runtime, on OPT-30B and a
  16 GB T4, keeping cache and activations on the CPU with blocks of 48×3
  gives 7.32 token/s against 1.57 for DeepSpeed's GPU-cache, row-by-row
  policy. On OPT-175B, one batch per block instead of eight cuts 0.69 to
  0.27. The price is latency: hours per block.
extended_by:
- SOTA-tmppcojc
---
<!-- inactive-ok-file: SOTA-tmppcojc — Proposed; cited as related work, its status noted where it bears -->

# SOTA-477: For latency-insensitive batch generation with a model larger than the GPU, offload the KV cache as well as the weights and reuse each loaded layer across a block of batches

## Source

Sheng, Zheng et al. (2023), [LIT-885](../literature.d/LIT-885.md) — §4.2, §6.1 (Tables 2 and 4),
Appendix A.4 (Tables 15, 19, 21, 24). Read, as [NOTE-445](../notes.d/NOTE-445.md).

## The practice

When a model does not fit on the GPU and the job is a batch of prompts whose
latency does not matter:

- **Put the KV cache and activations in host memory, not on the GPU.** The
  cache, not the weights, is what limits the batch. For OPT-175B at batch
  512 and 544 tokens it is 1.2 TB, 3.8× the weights
- **Load each layer once for a block of GPU batches.** Run every batch in
  the block through a layer before loading the next one, instead of running
  one batch through all layers per token
- **Overlap the next layer's weight load, the next batch's cache load and
  the previous batch's stores with the current compute**
- **With the cache on the CPU and prompts of 512 tokens or more, compute
  decode attention on the CPU**, moving the activations rather than the
  cache
- **If the weights and cache still spill to disk, compress both to 4 bits
  group-wise to fit in DRAM** — and only then

The instruction and its evidence come from [LIT-885](../literature.d/LIT-885.md), which introduced
the block schedule as the alternative to the row-by-row order every existing
offloader used. Its matched evidence is an ablation inside its own runtime.
On OPT-30B with a 512-token prompt, the full policy (GPU batch 48, three
batches per block, cache and activations on the CPU, CPU attention) gives
7.32 token/s. DeepSpeed's policy in the same runtime (cache on the GPU,
batch 8, one batch per block) gives 1.57. On OPT-175B, cutting the block
from eight GPU batches to one drops 0.69 to 0.27. Turning off CPU attention
drops 30B to 4.03, and turning off overlap to 5.86. Compressing weights and
cache to 4 bits lets the 175B run leave the disk and reach 1.12 token/s, at
a Lambada cost of 0.758 → 0.756 and a WikiText cost of 10.82 → 10.94
perplexity.

## Conditions

- **The price is latency, and it is large.** The best uncompressed 175B
  block (256 sequences of 32 tokens) takes 11,916 s. With 4 bits, 144
  sequences take 4,072 s. This is a practice for batch jobs, not serving
- **The headline ratios are not the evidence.** The 69× and 100× figures
  compare against FP16 baselines at batch 1–2, whose throughput is rounded
  to 0.01 token/s and whose own quantization was turned off. Use the
  in-runtime ablation above
- **Disk speed and the page cache matter.** The 175B figure of 0.69 falls
  to 0.49 with the OS page cache disabled and to 0.30 on a 0.5 GB/s disk.
  Part of the headline's "disk" reads were served from DRAM
- **Not for a model that fits.** At 6.7B FlexGen runs entirely on the GPU and
  ties Accelerate. Compression lowers 6.7B throughput in four of the six
  settings the paper reports
- **CPU attention and the paper's quantization do not combine.**
  Dequantizing on the CPU costs more than it saves, so the 4-bit runs turn
  CPU attention off
- **One group, OPT models, dummy weights, equal-length prompts.** The KV
  arithmetic assumes full multi-head attention. With grouped-query or
  latent attention ([SOTA-109](SOTA-109.md), [SOTA-147](SOTA-147.md)) the cache is several times smaller,
  and the balance between cache and weight traffic, which the paper's
  175B runtime puts at 7,046 against 3,047 s of decoding, moves
- **The accuracy evidence for 4 bits is thin.** Two metrics, weights and
  cache compressed together. The cache half is never measured alone

## What this does not say

**It is not a serving practice.** [SOTA-105](SOTA-105.md) and [SOTA-113](SOTA-113.md) assume the weights
are resident and spend freed memory on concurrent requests. This is the
other end, where the weights stream in and the job is throughput over hours.

**It does not say the LP search is needed.** The paper's own "no policy
search" rows are hand-changed policies, and the authors note manual tuning
often beats the search. The instruction is the placement and the schedule.
The cost-model habit it shares with [SOTA-228](SOTA-228.md) is that practice's, from
Pope et al., not this one's.

**Across machines.** [SOTA-tmppcojc](SOTA-tmppcojc.md) extends this practice to several offloading machines: split the layers across them by pipeline, which in this paper's Table 3 scaled decoding past 4× on four T4s but generation with prefill to only 3.2–3.4× at 32 output tokens.

## Known implementations

- FlexGen (github.com/FMInference/FlexGen), the source's own system
