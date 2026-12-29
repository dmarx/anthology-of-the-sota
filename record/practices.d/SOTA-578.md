---
number: 578
status: Deferred
formerly:
- SOTA-tmpp1kra
promote_when: >-
  A comparison, on the same model, of the diagonal fallback for oversized
  dimensions against full factors where they fit and against blocking the
  dimension into full factors of bounded size (LIT-158's alternative),
  reporting loss against wall-clock and memory, with more than one run per
  arm. What would not satisfy it: Shampoo results that use the fallback and
  do well, which is all the record has, or a sweep of block sizes that
  never runs the diagonal arm.
consensus: unassessed
consensus_note: >-
  The paper that states it gives one sentence (LIT-924, §5). The later
  Distributed Shampoo offers the diagonal fallback among several options and
  measures only blocking (LIT-158). Not assessed.
title: 'For a tensor dimension too large for a full Shampoo factor, fall back to a diagonal factor for that dimension only'
short_label: "Partly diagonal Shampoo"
version: 1
tags:
- training-optimization
- systems-optimization
date: '2026-12-10'
source:
# LIT-924 states the instruction and its threshold (§5) and proves a
# regret bound for the diagonal variant (Appendix A); no experiment isolates
# the fallback.
- LIT-924
introduced_by:
- LIT-924
implementations: []
summary: >-
  Gupta, Koren and Singer (2018), [LIT-924](../literature.d/LIT-924.md). When one dimension of a
  tensor is too large to store its factor or take its root, accumulate only
  the diagonal of that factor and keep full factors on the other
  dimensions. The paper used a threshold of about 1,200 "with no apparent
  sacrifice in performance", and proves a regret bound for the diagonal
  variant. No experiment compares it with anything. The record's measured
  alternative is blocking ([LIT-158](../literature.d/LIT-158.md)).
---

# SOTA-578: For a tensor dimension too large for a full Shampoo factor, fall back to a diagonal factor for that dimension only

## What to do

In Shampoo, when a tensor dimension is larger than a threshold (the original
paper used about 1,200), replace that dimension's factor
L = Σ G Gᵀ with its diagonal, diag(Σ G Gᵀ), which costs memory linear in the
dimension and no matrix root. Keep full factors on the tensor's other
dimensions unless they too exceed the threshold ([LIT-924](../literature.d/LIT-924.md) §5 and
Appendix A). The choice is made per dimension, not per tensor.

## Why

**It keeps the method usable without changing the model.** [LIT-924](../literature.d/LIT-924.md) §5
says the fallback lets Shampoo "train models where some of the tensors are
prohibitively large, and without having to modify either the architecture
or the code", and reports a threshold of "around 1200 for each dimension to
trigger the diagonal version with no apparent sacrifice in performance". No
experiment varies the threshold or runs without the fallback.

**The guarantee survives.** Appendix A proves a regret bound of the same
kind for the variant in which both dimensions are diagonal, and notes that
the choice can be made independently per dimension. That bound is convex
and online, like the full one, and is not evidence about training a
network.

## Conditions

**Unmeasured.** The sentence in §5 is the whole of the empirical support.
The one experiment where the fallback must have fired is LM1B, whose
largest layers are (2000, 256) (§6), so the 2000 side would have exceeded
the threshold. That model is also where Shampoo ran 28.7% fewer steps per
second than SGD (Table 1). Neither number isolates the fallback.

**The alternative the record has measured is blocking.** Distributed
Shampoo ([LIT-158](../literature.d/LIT-158.md), §4.2) handles large dimensions by splitting the tensor
into blocks of at most a maximum size and giving each block full factors;
it lists the diagonal method as the cheapest of several options. Its Table 5
(ImageNet ResNet-50, 90 epochs) sweeps the maximum block size from 1,024 to
8,192 and finds validation accuracy between 77.27% and 77.51% with overhead
rising from 5.15% to 8.40%, against Nesterov's 76.94%. That shows full
factors on bounded blocks losing little as blocks shrink to about the
original paper's threshold. It does not test the diagonal fallback, so it
cannot say which of the two to prefer.

**Scale.** The models in [LIT-924](../literature.d/LIT-924.md) are 1.65M to 13.5M parameters. In a
model whose hidden size is in the thousands, most weight matrices would
cross a 1,200 threshold on both sides, and Shampoo would become a
diagonal method on them, which is a different claim about where the
benefit of [SOTA-165](SOTA-165.md)'s class comes from.

## Source

Gupta, Koren and Singer (2018), [LIT-924](../literature.d/LIT-924.md) — [ARXIV-1802.09568](https://arxiv.org/abs/1802.09568).

## Known implementations

- Distributed Shampoo (Meta's PyTorch implementation) offers a diagonal
  method for large dimensions alongside blocking, with
  `max_preconditioner_dim` as the threshold for both ([LIT-158](../literature.d/LIT-158.md), §4.2).
