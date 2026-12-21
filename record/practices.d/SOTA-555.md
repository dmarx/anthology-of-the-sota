---
number: 555
status: Deferred
formerly:
- SOTA-tmphvs2m
promote_when: >-
  A comparison on one sparse-attention model of hierarchical candidate
  restriction against every indexer scoring the full context, at matched
  training, reporting long-context retrieval at the deployed length (RULER
  or MRCR at 128K and beyond) and measured decode latency, with the
  candidate-pool size varied and the gap judged against run-to-run
  variance. What would not satisfy it: a complexity count, which is
  arithmetic and not in doubt, or another model shipping the mechanism.
consensus: unreplicated
consensus_note: >-
  One model, DeepSeek-V4.1-Flash (LIT-877), which introduces it in
  post-training and reports neither its quality cost nor its measured
  speed. The block-level pruning it builds on (HISA, Xu et al. 2026, arXiv
  2603.28458) is not in the record. LIT-877's conclusion names "potential selection errors in CSA2"
  as an uncharacterized boundary.
title: "In a learned-indexer sparse attention, let the first indexer pick candidate blocks by their best token score and have later layers' indexers search only those blocks, with the same restriction in training"
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-877 (§2.3.2, Figure 5, §4.2.1) states the mechanism and its
# configuration, and argues its cost by complexity. It measures nothing.
- LIT-877
introduced_by:
# Pruning pooled blocks before token-level indexing is HISA's (not in the
# record), within one layer. Letting a shallower indexer set the search
# domain of deeper ones is LIT-877's, which says so in §2.3.2.
- LIT-877
extends:
- SOTA-138
implementations:
- DeepSeek-V4.1-Flash (decoder only)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §2.3.2. Each indexer in a learned sparse
  attention scores the whole visible context, so its cost grows with
  length even when attention does not. Let the first indexer also give
  each block of 8 positions its best token score and keep the top 2,048
  blocks; deeper indexers then score only those 16,384 positions, a cost
  that no longer grows with context. Applied identically in post-training.
  No quality or speed number is given.
---
<!-- pattern-ok-file: retired-citations SOTA-463, SOTA-473 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-555: In a learned-indexer sparse attention, let the first indexer pick candidate blocks by their best token score and have later layers' indexers search only those blocks, with the same restriction in training

## What to do

This extends [SOTA-138](SOTA-138.md), which trains a learned top-k indexer in every
sparse-attention layer. It changes what the deeper indexers search, and
only exists because such indexers are there to restrict.

In a stack of layers that each run their own learned indexer:

1. Let the first indexing layer score every causally visible position, as
   usual, and take its own top-k for attention.
2. In the same pass, give each block of consecutive positions the
   **maximum** index score among its positions, and keep the highest-scoring
   blocks. Their positions form a candidate pool much larger than top-k.
3. Let every later indexer score only the candidate pool and pick its own
   top-k from it.
4. Train with the same restriction you will serve with, so the deeper
   indexers learn within the search domain they will have.

DeepSeek-V4.1-Flash's configuration ([LIT-877](../literature.d/LIT-877.md), §4.2.1): blocks of 8
positions, up to 2,048 blocks kept, so 16,384 candidates; final top-k 512.
It is used only in the decoder, where the first group's Full layer builds
the pool and the four Reindex layers search it.

## Why

**Indexer cost grows with context even when attention does not.**
A learned indexer scores every earlier position. [LIT-877](../literature.d/LIT-877.md) observes that
after reusing selections across layers, "the remaining indexers still
score the full causally visible context", which "remains a major
computational bottleneck" at very long context. With a fixed pool, each
deeper indexer's per-query cost is "bounded independently of context
length". The first layer still scans everything.

**It adds no state.** The pool comes from scores the first indexer
computes anyway. [LIT-877](../literature.d/LIT-877.md) frames this as information from shallower
indexers "naturally" restricting deeper ones.

**Two neighbours do something different.** [SOTA-463](SOTA-463.md) shares the
selection itself, so a reusing layer does no indexing at all.
[SOTA-473](SOTA-473.md) shares the cache and lets some layers re-select their own top-k.
This practice keeps per-layer re-selection but bounds where it may look.
In V4.1 it is applied to [SOTA-473](SOTA-473.md)'s re-selecting layers.

## Conditions

- **Nothing measured.** No quality cost, no measured latency, no
  comparison with unrestricted deeper indexers. The cost argument is a
  complexity count
- **Errors propagate down.** A position outside the first layer's top
  blocks cannot be chosen by any later layer. Max-pooling keeps a block
  for its single best position, so a block that matters to a deeper layer
  for a different position can be lost. [LIT-877](../literature.d/LIT-877.md)'s conclusion names
  sparse-selection errors as an untested boundary, and the open question
  is long-context retrieval
- **Post-training only.** V4.1 introduced it after pretraining, which ran
  with unrestricted indexers. Whether it can be used from the start is
  not tested
- **Decoder only, one configuration.** No pool size other than 16,384 is
  reported, and the encoder does not use it

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §2.3.2 and §4.2.1.

## Known implementations

- DeepSeek-V4.1-Flash (decoder)
