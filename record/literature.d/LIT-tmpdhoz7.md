---
status: Deferred
status_note: seeded from the abstract on 2026-12-10; §IV-A skimmed and on record as NOTE-tmpty9sw; not read in full
title: 'Training Foundation Models on a Full-Stack AMD Platform: Compute, Networking, and System Design'
version: 1
tags:
- systems-optimization
- model-architecture
- distributed-optimization
date: '2026-12-10'
published: '2025-11-21'
arxiv: '2511.17127'
first_author: 'Anthony'
keywords:
- 'mixture-of-experts'
- 'AMD MI300X'
- 'Pollara networking'
- 'collective communication'
- 'hardware-aware model sizing'
- 'ZAYA1'
- 'MLP router'
- 'residual scaling'
implementations:
- 'ZAYA1-base'
summary: >-
  Anthony et al. (2025), [ARXIV-2511.17127](https://arxiv.org/abs/2511.17127). Zyphra's report of MoE pretraining entirely on AMD MI300X GPUs with Pollara networking: collective and kernel microbenchmarks, MI300X-aware sizing rules for attention and MLP blocks, the training stack, and a preview of ZAYA1-base (760M active, 8.3B total). Its architecture section introduces the ZAYA1 router (an MLP over a down-projected state mixed with the previous layer's) and residual scaling, both credited with gains that it does not quantify.
---
<!-- inactive-ok-file: NOTE-tmpty9sw, SOTA-tmp9np00, SOTA-tmpcc84y — Deferred/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmpdhoz7: Training Foundation Models on a Full-Stack AMD Platform: Compute, Networking, and System Design

Quentin Anthony, Yury Tokpanov, Skyler Szot, Srivatsan Rajagopal, Praneeth Medepalli, Anna Golubeva, Vasu Shyam, Robert Washbourne, Rishi Iyer, Ansh Chaurasia, Tomas Figliolia, Xiao Yang, Abhinav Sarje, Drew Thorstensen, Amartey Pearson, Zack Grossbart, Jason van Patten, Emad Barsoum, Zhenyu Gu, Yao Fu, Beren Millidge (2025), Zyphra and AMD — [ARXIV-2511.17127](https://arxiv.org/abs/2511.17127)

## Key takeaways

- Claimed: the first large-scale MoE pretraining study on pure AMD
  hardware, with microbenchmarks of all core collectives over Pollara
  across message sizes and GPU counts, and MI300X microbenchmarks of kernel
  sizing and memory bandwidth.
- Claimed: MI300X-aware sizing rules for attention and MLP blocks, and MoE
  widths chosen to optimize training throughput and inference latency
  jointly.
- Claimed: ZAYA1-base (760M active, 8.3B total) is comparable to Qwen3-4B
  and Gemma3-12B and outperforms Llama-3-8B and OLMoE on reasoning,
  mathematics and coding benchmarks.
- Stated in §IV-A, without numbers: the ZAYA1 router (down-projection to
  R = 256, Exponential Depth Averaging with the previous layer's router
  representation, a three-layer GeLU MLP, top-1 with a PID-style balancing
  bias) "can significantly improve the performance of MoE models"; parameter-
  matched ablations favour it as a place for marginal parameters; it makes
  a residual (shared) expert unnecessary; and top-1 beat higher top-k in
  FLOP-matched experiments with it.
- Stated in §IV-A, without numbers: residual scaling, a learned per-channel
  coefficient and bias applied to the residual stream and to each layer's
  input before RMSNorm, "achieves the same benefits as Qwen's proposed
  attention gating scheme" at negligible cost and helps control residual
  norm growth.

*Seeded from the abstract, with §IV-A (architecture) read. What follows is what the work says about itself.*

The report argues that AMD's hardware, network and software stack are now
mature enough for competitive large-scale pretraining, and documents the
systems work and the model that show it. The architecture it previews, CCA
attention, the ZAYA1 router and residual scaling, is the one the ZAYA1-8B
report ([LIT-867](LIT-867.md)) later describes in more detail.

## Standing in the record

Registered because two practices filed from [LIT-867](LIT-867.md) name this report as
where ZAYA1's architecture first appeared. [SOTA-tmp9np00](../practices.d/SOTA-tmp9np00.md) (route with a
small MLP over a down-projected state mixed with the previous layer's
router state) holds it as `introduced_by`: §IV-A states that router, with
top-1 routing and no shared expert, in the same form. [SOTA-tmpcc84y](../practices.d/SOTA-tmpcc84y.md)
(a learned per-channel scale and shift on the residual stream and each
branch) cites it in its body as the earlier form: here the second scale
and shift sit on the layer's input before RMSNorm, not on its output, so
it is not the same instruction, and that practice's `introduced_by` stays
[LIT-867](LIT-867.md). `Deferred` because nobody has read it in full here, not on merit;
the architecture claims it makes are unquantified in the parts read. The
skim of its architecture section is [NOTE-tmpty9sw](../notes.d/NOTE-tmpty9sw.md) (`Skimmed`).
