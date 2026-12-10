---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §3 and §4 checked for the parallel layers and the fine-tuning; not read through, and the skim is on record as NOTE-tmp07o7i
title: 'CQIL: Inference Latency Optimization with Concurrent Computation of Quasi-Independent Layers'
version: 1
tags:
- inference-optimization
- model-architecture
- distributed-optimization
date: '2026-12-10'
published: '2024-04-10'
arxiv: '2404.06709'
first_author: 'Zou'
keywords:
- 'inference latency'
- 'quasi-independent layers'
- 'concurrent computation'
- 'bypassing'
- 'LLaMA'
implementations: []
summary: >-
  Zou et al. (2024), [ARXIV-2404.06709](https://arxiv.org/abs/2404.06709). Adjacent middle layers of an LLM see similar inputs, so some can be fed the same input and run concurrently on separate devices to cut the latency that accumulates with depth. A bypassing technique passes attention outputs between the concurrent layers to limit the information lost. The abstract claims up to 48.3% lower latency on LLaMA-33B with performance close to the original.
---
<!-- inactive-ok-file: NOTE-tmp07o7i, SOTA-tmp5a1p6 — Deferred/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmp4ks4c: CQIL: Inference Latency Optimization with Concurrent Computation of Quasi-Independent Layers

Longwei Zou, Qingyang Wang, Han Zhao, Jiangang Kong, Yi Yang, Yangdong Deng (2024) — [ARXIV-2404.06709](https://arxiv.org/abs/2404.06709)

## Key takeaways

- Claimed: tensor parallelism and quantization reduce per-layer latency
  but not the latency that accumulates over the number of layers, and
  removing layers costs too much quality.
- Claimed: inputs to adjacent layers are similar, so layers can be
  identified as quasi-independent and computed concurrently.
- Claimed: a bypassing technique mitigates the information lost by
  running them concurrently.
- Claimed: on LLaMA models, latency falls by up to 48.3% on LLaMA-33B while
  performance stays close to the original.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

CQIL replaces the input of a layer in the middle of a pretrained model with
the input of a layer some distance earlier, so that the two can run at the
same time on different GPUs, and sends attention outputs between them to
recover part of the lost dependence (§3, Figure 3). It applies this to
pretrained models without retraining, and reports that a LoRA fine-tune on
0.5B tokens of pretraining data brings performance most of the way back
(§4.4). Latency is measured on A100s against a sequential baseline and
tensor parallelism.

## Standing in the record

Registered because [SOTA-tmp5a1p6](../practices.d/SOTA-tmp5a1p6.md) (run a frozen decoder's middle layers in
parallel and loop the block) names it as the earlier proposal of running a
frozen model's layers in parallel to save latency. It is the older,
narrower form: parallel without the loop, which is Transformer Layers as
Painters' own ([LIT-tmp5deos](LIT-tmp5deos.md)), so the practice's origin stays with that
paper. Unlike the practice's source, it times its method. `Deferred`
because nobody has read it here, not on merit.

The sections read while registering it are recorded as [NOTE-tmp07o7i](../notes.d/NOTE-tmp07o7i.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
