---
number: 579
status: Proposed
formerly:
- SOTA-tmppcojc
promote_when: >-
  A comparison, on several machines that each offload, of pipeline
  parallelism against the same number of independent single-machine copies
  (data parallelism) running the same offloading runtime and policy search,
  measured end to end, prefill included, at two or more output lengths, so
  that the crossover the decode-only figures imply is observed rather than
  extrapolated. By a group other than FlexGen's, on a model family other
  than OPT. What would not count: another comparison against DeepSpeed's
  multi-GPU ZeRO inference with the cache on the GPU, which changes the
  schedule and placement as well as the parallelism.
consensus: unreplicated
consensus_note: >-
  One group, one table, one hardware setup (four machines with one T4
  each). The data-parallel alternative it argues against was not run; it is
  taken as exactly linear. Whether later offloading engines partition this
  way has not been assessed.
title: 'To scale offloaded batch generation across machines, split the layers across them by pipeline parallelism, when the outputs are long enough for decoding to dominate'
version: 1
tags:
- inference-optimization
- distributed-optimization
- systems-optimization
date: '2026-12-10'
source:
# LIT-885 (FlexGen) holds the only measurement: Table 3, one GPU against
# four machines in a pipeline, generation and decode-only throughput.
- LIT-885
introduced_by:
# Pipeline parallelism itself is older (GPipe, Megatron); combining it with
# a single-device offloading runtime, so each stage reuses the one-GPU
# policy search, is FlexGen's (§4.4).
- LIT-885
extends:
- SOTA-477
implementations:
- FlexGen
summary: >-
  Sheng, Zheng et al. (2023), [LIT-885](../literature.d/LIT-885.md). With four machines that each offload,
  giving each a quarter of the layers lets each hold more of its share in
  fast memory and run larger batches. On OPT-30B and OPT-175B on T4s,
  decoding throughput rose 4.25× and 4.65× over one machine, more than the
  4× that four independent copies would give at best. Generation throughput
  with prefill included rose only 3.2× and 3.4× at 32 output tokens, below
  that 4×, because of pipeline bubbles in prefill. So pipelining beats
  copies only once decoding dominates, and that crossover is inferred, not
  measured; the copies were not run.
---
<!-- pattern-ok-file: retired-citations SOTA-477 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-579: To scale offloaded batch generation across machines, split the layers across them by pipeline parallelism, when the outputs are long enough for decoding to dominate

## What to do

When a latency-insensitive batch job is already running under [SOTA-477](SOTA-477.md)'s
offloading regime (weights and KV cache streamed from host memory or disk,
each loaded layer reused across a block of batches) and more machines
become available:

1. Partition the model's layers equally across the machines, so each runs
   an `l/m`-layer model.
2. Run the single-machine policy search for that smaller model on each
   machine; with fewer layers each machine can keep more in GPU and CPU
   memory, raise its batch and block size, or stop spilling to disk.
3. Pipeline micro-batches across the stages, inside the block schedule.
4. Prefer this to running independent full copies only when the generated
   outputs are long enough that decoding, not prefill, sets the time.

## Why

**Splitting the model relieves each machine's memory, which is what
offloading is limited by.** FlexGen ([LIT-885](../literature.d/LIT-885.md), §4.4) argues that one GPU
under offloading is "heavily limited by I/O and has a low GPU utilization",
and that giving each machine fewer layers reduces memory pressure enough to
move from small to large batches, or from disk to CPU-only offloading,
which "can potentially lead to a super-linear scaling in decoding". It
chose pipeline over tensor parallelism for its low communication cost.

**The measurement, Table 3 of [LIT-885](../literature.d/LIT-885.md)** (prompt 512 tokens, 32 output
tokens, four machines with one T4 each against one T4, token/s):

| | 6.7B | 30B | 175B |
|---|---|---|---|
| generation, 1 GPU | 25.26 | 7.32 | 0.69 |
| generation, 4 GPUs | 201.12 | 23.61 | 2.33 |
| ratio | 8.0× | 3.2× | 3.4× |
| decoding only, 1 GPU | 38.28 | 11.52 | 0.83 |
| decoding only, 4 GPUs | 764.65 | 48.94 | 3.86 |
| ratio | 20.0× | 4.25× | 4.65× |

(Ratios are the record's arithmetic.) Decoding throughput, which assumes
prefill is done, scales past 4× at every size. Generation throughput, which
counts prefill, falls short of 4× for the two models that need offloading,
which the authors attribute to pipeline bubbles in prefill and to a
workload that generates only 32 tokens. They conclude that with more tokens
generated "pipeline parallelism will show its benefits as decoding time will
dominate". That conclusion is an extrapolation from the split, and it is the
condition in the title.

## Conditions

**The alternative was assumed, not run.** The paper says four independent
FlexGen instances in data parallel would give linear scaling, and does not
measure them. So "beats copies" means beats an ideal 4×. At 32 output tokens
the pipeline loses to that ideal on the 30B and 175B models, by the paper's
own numbers. DeepSpeed on four GPUs (50.00, 6.40 and 0.05 token/s) uses ZeRO
data parallelism with the row-by-row schedule and the cache on the GPU, so
it is not the matched comparison.

**The 6.7B row is a different regime.** On one T4, FlexGen runs OPT-6.7B
from GPU memory ([LIT-885](../literature.d/LIT-885.md)'s entry: it "fits on the GPU" and ties Accelerate),
so its 8× and 20× come from four GPUs' worth of room for batch and cache,
not from relieving offloading, and the paper does not break them down. The
offloading case is the 30B and 175B rows.

**One setup, no detail on the interconnect.** Four machines with one T4
each; the network between them, the per-stage policies and the number of
micro-batches for Table 3 are not given. Single runs, dummy weights,
equal-length prompts, OPT models, as for [SOTA-477](SOTA-477.md).

**Latency is not the target.** Like [SOTA-477](SOTA-477.md), this is for batch jobs; a
pipeline adds per-token latency across stages and tensor parallelism is
what the paper names for single-query latency.

## Source

Sheng, Zheng et al. (2023), [LIT-885](../literature.d/LIT-885.md) — §4.4, §6.1, Table 3.

## Known implementations

- FlexGen (github.com/FMInference/FlexGen), the source's own system
