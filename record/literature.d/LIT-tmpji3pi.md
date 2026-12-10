---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §3 checked for the drafter's architecture; not read through, and the skim is on record as NOTE-tmpxjdkj
title: 'GliDe with a CaPE: A Low-Hassle Method to Accelerate Speculative Decoding'
version: 1
tags:
- inference-optimization
- model-architecture
- attention-techniques
date: '2026-12-10'
published: '2024-02-03'
arxiv: '2402.02082'
first_author: 'Du'
keywords:
- 'speculative decoding'
- 'draft model'
- 'KV cache reuse'
- 'cross-attention'
- 'proposal expansion'
implementations: []
summary: >-
  Du et al. (2024), [ARXIV-2402.02082](https://arxiv.org/abs/2402.02082). Two changes to plain speculative decoding with a frozen target. GliDe adds to each layer of a small draft model a cross-attention sub-layer that reads the target's cached keys and values; CaPE uses the drafter's confidence to add extra candidate tokens for verification. The abstract claims walltime speedups on Vicuna of up to 2.17× with GliDe and 2.61× with CaPE added.
---
<!-- inactive-ok-file: NOTE-tmpxjdkj, SOTA-tmp7dqrx, SOTA-tmpbhwv4 — Deferred/Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmpji3pi: GliDe with a CaPE: A Low-Hassle Method to Accelerate Speculative Decoding

Cunxiao Du, Jing Jiang, Xu Yuanchen, Jiawei Wu, Sicheng Yu, Yongqi Li, Shenggui Li, Kai Xu, Liqiang Nie, Zhaopeng Tu, Yang You (2024) — [ARXIV-2402.02082](https://arxiv.org/abs/2402.02082)

## Key takeaways

- Claimed: a draft model that reuses the target LLM's cached keys and
  values (GliDe) proposes tokens the target is more likely to accept, and
  significantly reduces expected decoding latency.
- Claimed: a proposal expansion that uses the drafter's confidence scores
  to pick additional candidate tokens for verification (CaPE) adds to the
  gain.
- Claimed: walltime speedups on Vicuna models of up to 2.17× with GliDe and
  2.61× with CaPE as well.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

GliDe inserts a cross-attention sub-layer between the self-attention and
feed-forward sub-layers of every draft layer. Its queries come from the
drafter; its keys and values are the target's cache for the prefix the
target verified in the previous round, each draft layer reading one of the
target's top layers (§3). The drafter keeps its own self-attention over the
sequence, so it reads the target's cache in addition to its own, not
instead of it. The drafters are small LLaMA-style models (the 68M
structure is the starting point) trained with the target frozen. CaPE
expands a single draft sequence with extra candidates at positions where
the drafter is unsure and verifies them together.

## Standing in the record

Registered because [SOTA-tmp7dqrx](../practices.d/SOTA-tmp7dqrx.md) (let the drafter cross-attend to the
target's KV cache instead of prefilling its own) named it as the earliest
statement of that design. On checking §3 it is an older and narrower form:
GliDe adds the cross-attention to the target's cache but keeps the
drafter's own self-attention cache, so it does not state the "instead of"
that practice recommends, and the practice's origin stays empty.
[SOTA-tmpbhwv4](../practices.d/SOTA-tmpbhwv4.md) also names GliDe with CaPE among the partly dynamic draft
trees that came before EAGLE-2. `Deferred` because nobody has read it here,
not on merit.

The sections read while registering it are recorded as [NOTE-tmpxjdkj](../notes.d/NOTE-tmpxjdkj.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
