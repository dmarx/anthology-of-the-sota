---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §4 checked for the tree mask and the sampling rule; not read
title: 'SpecInfer: Accelerating Generative Large Language Model Serving with Tree-based Speculative Inference and Verification'
version: 1
tags:
- inference-optimization
- attention-techniques
- systems-optimization
date: '2026-12-10'
published: '2023-05-16'
arxiv: '2305.09781'
first_author: 'Miao'
keywords:
- 'speculative inference'
- 'token tree'
- 'tree-based parallel decoding'
- 'LLM serving'
implementations:
- 'FlexFlow'
summary: >-
  Miao et al. (2023), [ARXIV-2305.09781](https://arxiv.org/abs/2305.09781). Small speculative models draft a token tree rather than a single sequence, and the large model verifies every candidate in the tree in one parallel pass, under a causal mask shaped to the tree. The abstract claims the output distribution is provably preserved, and speedups of 1.5–2.8× for distributed and 2.6–3.5× for offloading-based serving over existing systems.
---

# LIT-tmpudcfc: SpecInfer: Accelerating Generative Large Language Model Serving with Tree-based Speculative Inference and Verification

Xupeng Miao, Gabriele Oliaro, Zhihao Zhang, Xinhao Cheng, Zeyu Wang, Zhengxin Zhang, Rae Ying Yee Wong, Alan Zhu, Lijie Yang, Xiaoxiang Shi, Chunan Shi, Zhuoming Chen, Daiyaan Arfeen, Reyna Abhyankar, Zhihao Jia (2023) — [ARXIV-2305.09781](https://arxiv.org/abs/2305.09781)

## Key takeaways

- Claimed: organizing the small models' predictions as a token tree, each
  node a candidate sequence, and verifying the whole tree against the LLM
  in parallel cuts end-to-end latency and compute for generative serving.
- Claimed: the LLM is used as a token-tree verifier rather than an
  incremental decoder, and model quality is provably preserved.
- Claimed: 1.5–2.8× over existing LLM serving systems for distributed
  inference and 2.6–3.5× for offloading-based inference, with the same
  generative performance.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

SpecInfer drafts with one or more small speculative models and builds a
token tree from their outputs, by expanding a single model's top-k
candidates or by merging several models' sequences. The LLM scores every
node of the tree in one kernel, using what the paper calls a
topology-aware causal mask, under which each token attends only to its
ancestors. For sampled decoding it states a multi-step speculative sampling
rule for verifying a tree and claims a proof that it preserves the LLM's
distribution (§4). The system is released in FlexFlow.

## Standing in the record

Registered as the origin of [SOTA-tmp4ix89](../practices.d/SOTA-tmp4ix89.md) (its `introduced_by`): drafting a
tree of candidates and verifying it in one tree-attention pass is the
instruction that practice gives, and EAGLE ([LIT-tmpxdztf](LIT-tmpxdztf.md)) attributes its
tree verification to this paper. `Deferred` because nobody has read it here,
not on merit. Its proof of the tree sampling rule, which the practices on
tree drafting say no paper in the record supplies, is the first thing a
reading should check.
