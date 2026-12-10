---
status: Skimmed
paper: LIT-tmp4ks4c
title: 'CQIL: Inference Latency Optimization with Concurrent Computation of Quasi-Independent Layers'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. CQIL feeds a middle layer the input of a layer some distance earlier so that the two run concurrently on separate GPUs, without looping, and times it on 8 A100s with latency averaged over batch sizes 1 to 256.
---
<!-- inactive-ok-file: LIT-tmp4ks4c, SOTA-tmp5a1p6, SOTA-tmp9sqkn, SOTA-tmpjhp18 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmp07o7i: CQIL: Inference Latency Optimization with Concurrent Computation of Quasi-Independent Layers

*What was read: the abstract, the introduction's framing and part of the
related work (parallelism, parallel-architecture pretraining), Figure 3's
caption and the equation beside it (§3), §4.4 on fine-tuning, and the
evaluation-setup paragraph on how latency was measured, as extracted text.
Not read: the layer-similarity analysis, the bypassing details, the results
tables, §5's trade-offs beyond one paragraph, and the appendix. Read on
2026-12-10 to place it against [SOTA-tmp5a1p6](../practices.d/SOTA-tmp5a1p6.md).*

## Contribution

From what was read: a way to cut the latency that accumulates with depth in
a pretrained LLM by computing some middle layers concurrently, with a
bypass that passes attention outputs between concurrent layers.

## Key insight

Adjacent middle layers see similar inputs, so a layer can be given an
earlier layer's input with little loss, and then the two need not wait for
each other.

## Key results

Not read from the tables. The abstract's up to 48.3% latency reduction on
LLaMA-33B was not checked. The setup paragraph says latency is measured on
one machine with 8 A100 GPUs connected by NVLink and reported as the
average reduction across batch sizes from 1 to 256.

## Claims

Not filled: this is a skim.

## Method

- In the residual form x_{L+1} = x_1 + F_1(x_1) + … + F_L(x_L), layer l's
  input x_l is replaced by x_{l−k}, the input of layer l − k, and the rest
  is kept; this is repeated over a range of layers (§3).
- Concurrent layers run on different GPUs. The bypassing technique sends
  layer 1's attention output to layer 2's GPU, recovering part of the
  dependence (Figure 3).
- No training is required. A LoRA fine-tune on 0.5B tokens of the
  pretraining data is reported as "sufficient to almost reach the original
  performance" (§4.4); the authors read this as middle layers already
  behaving like ensembles.
- The latency gain needs extra GPUs; the authors suggest choosing the
  bypass distance by the speed of the links between them.

## Bearing on the record

- [SOTA-tmp5a1p6](../practices.d/SOTA-tmp5a1p6.md) (run a frozen decoder's middle layers in parallel and loop
  the block) cites CQIL as the earlier proposal. It is the older, narrower
  form, parallel without the loop, and the practice's origin stays with
  [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md). Unlike that practice's source, CQIL times its method, but
  as an average over batch sizes 1 to 256 and with extra GPUs, which is a
  different trade from running a block in parallel on one device.
- [SOTA-tmp9sqkn](../practices.d/SOTA-tmp9sqkn.md): averaging latency reduction across batch sizes 1 to 256
  is the kind of single number that practice says hides the batch
  dependence.

## Limitations

Not assessed beyond what was read.

## Open questions

- The per-batch-size latencies behind the average, and whether the gain
  survives at large batch.
- How the quality loss compares with deleting the same number of layers
  chosen by similarity ([SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md)), at matched latency.
