---
number: 601
status: Proposed
formerly:
- SOTA-tmpwisjz
promote_when: >-
  A published comparison of per-head against whole-matrix orthogonalization
  of the attention projections, everything else matched, reporting loss and
  downstream benchmarks as numbers with more than one seed per arm, and
  saying which projections were split (query and key only, or value too).
  What would not satisfy it: another model report that ships per-head Muon
  and says it "outperforms" the whole-matrix form, or a cheaper
  Newton-Schulz step, which is a cost claim and not a quality one.
consensus: emerging
consensus_note: >-
  Three labs ship it in their 2026 flagship reports: Kimi K3 (LIT-131) for
  query, key and value, Qwen3.8-Flash-Next (LIT-152) for the fused qkv
  projection split per head, and DeepSeek-V4.1-Flash (LIT-877) for query
  and key, which also names GLM-5 (not in the record) as an adopter. Two of
  the three say an in-house comparison favoured it and neither shows it;
  Kimi K3 gives an intuition and no ablation. Adoption by several groups,
  with no published number (DP-005).
title: 'Under Muon, orthogonalize the attention projections one head at a time, not as whole matrices'
short_label: "Per-head Muon"
version: 1
tags:
- training-optimization
- attention-techniques
date: '2026-12-10'
source:
# LIT-877 (§2.5) reports that head-wise Muon on query and key weights
# "outperforms vanilla Muon", without a number. LIT-152 (§3.1) reports
# that splitting the fused qkv projection per head before Newton-Schulz
# "improves both loss and downstream benchmarks", without a number, and
# gives the general argument for splitting. Both are in-house comparisons
# stated in words; neither paper shows one.
- LIT-877
- LIT-152
introduced_by:
# Kimi K3 (LIT-131, §2.5, "Per-Head Muon") is the earliest statement in
# the record. LIT-877 also credits GLM-5, which is not in the record and
# may be earlier. LIT-131 gives no ablation, so it is the origin here and
# not a source.
- LIT-131
extends:
- SOTA-121
implementations:
- Kimi K3 (query, key and value)
- Qwen3.8-Flash-Next (fused qkv split per head)
- DeepSeek-V4.1-Flash (query and key)
- GLM-5 (as reported by DeepSeek-V4.1-Flash)
summary: >-
  Kimi K3 ([LIT-131](../literature.d/LIT-131.md)), Qwen3.8-Flash-Next ([LIT-152](../literature.d/LIT-152.md)) and DeepSeek-V4.1-Flash
  ([LIT-877](../literature.d/LIT-877.md)). Split each attention projection's momentum along the head
  dimension and orthogonalize every head's block separately, so that heads
  with large gradients do not set the update direction for the rest. Two
  of the three labs say this beat whole-matrix Muon in their own runs; no
  paper shows the comparison.
---

# SOTA-601: Under Muon, orthogonalize the attention projections one head at a time, not as whole matrices

## What to do

This builds on [SOTA-121](SOTA-121.md)'s Muon recipe (decoupled weight decay, update RMS
matched to AdamW) and changes one thing in it: how the attention
projections' update is orthogonalized. Do not run Newton-Schulz on the whole
query, key or value projection matrix. Partition its momentum along the
head dimension, orthogonalize each head's block on its own, and put the
blocks back. Compute any shape-dependent update scaling from the per-head
block's shape, not the full matrix's.

The labs differ on which projections:

- **Query and key** in DeepSeek-V4.1-Flash. [LIT-877](../literature.d/LIT-877.md) states it for query
  weights in §2.5 and for "Query and Key weights" in its configuration.
- **Query, key and value** in Kimi K3 ([LIT-131](../literature.d/LIT-131.md)).
- **The fused qkv projection, split per head**, in Qwen3.8-Flash-Next
  ([LIT-152](../literature.d/LIT-152.md)), along with the Gated DeltaNet input projection.

## Why

**One preconditioner for many heads.** Read as preconditioned gradient
descent, whole-matrix Muon applies one preconditioner to every head of a
projection. [LIT-877](../literature.d/LIT-877.md) argues that heads are heterogeneous and that per-head
orthogonalization gives each its own, and reports that "head-wise Muon
outperforms vanilla Muon", with no figure or table. [LIT-131](../literature.d/LIT-131.md)'s version of
the argument, as the record's note on it summarizes it, is that full-matrix
orthogonalization treats the heads as one coupled block, so heads with
larger gradient or momentum scale dominate the shared direction while the
smaller ones are under-normalized. It claims more balanced learning across
heads and better stability at scale, and gives no ablation.

**Orthogonalizing a concatenation mixes unrelated operators.** [LIT-152](../literature.d/LIT-152.md)
states the general rule this is a case of. Megatron-style code stores
qkv, the SwiGLU input and the Gated DeltaNet input as single fused
matrices that are semantically several independent linear maps.
Orthogonalizing the fused matrix "mixes singular directions across
unrelated sub-blocks" and derives the update's scale from the wrong shape.
Qwen splits every fused matrix before Newton-Schulz, and splits qkv and
the Gated DeltaNet input "at per-head granularity, which improves both
loss and downstream benchmarks". The gate/up split of the SwiGLU input left
loss "essentially unchanged" with benchmarks slightly better. No number is
given for either.

**It is also cheaper.** Newton-Schulz on tall per-head blocks costs less
than on the full matrix ([LIT-131](../literature.d/LIT-131.md)). That is a side benefit, not the reason.

## Conditions

- **No published number.** Every comparison is in-house and reported in a
  sentence. The consensus is adoption by several labs, which says the
  choice was made, not that it was right ([DP-005](../../docs/design-principles.md#dp-5))
- **Which projections is unsettled.** DeepSeek applies it to query and key;
  Kimi and Qwen include value. Nobody compares the two scopes
- **The gain may sit where Muon pays least.** [SOTA-121](SOTA-121.md) records Wang et al.'s
  block ablation ([LIT-654](../literature.d/LIT-654.md)): Muon on query and key recovers little of
  full Muon's advantage over Adam, and value, output and the FFN recover
  nearly all of it. Splitting the query and key update per head changes
  the block where Muon was measured to matter least. Whether per-head
  value updates matter more is untested
- **Frontier scale only.** The three adopters train MoEs of about 125B to
  2.8T parameters. Whether the effect, if any, survives at small scale is untested
- **It interacts with the rest of the Muon recipe.** Kimi K3 pairs it with
  QK-Clip ([SOTA-131](SOTA-131.md)), which also acts per head. No report separates the two

## Source

Kimi Team (2026), [LIT-131](../literature.d/LIT-131.md), §2.5 (origin in the record). DeepSeek-AI (2026),
[LIT-877](../literature.d/LIT-877.md), §2.5 and §4.2.2. Qiu et al. (2026), [LIT-152](../literature.d/LIT-152.md), §3.1.

## Known implementations

- Kimi K3, Qwen3.8-Flash-Next, DeepSeek-V4.1-Flash; GLM-5 as reported by
  DeepSeek
