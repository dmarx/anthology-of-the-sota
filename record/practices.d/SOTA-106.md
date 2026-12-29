---
number: 106
status: 'Active'
title: 'Use flash-attention-2 over original flash-attention when available'
short_label: "FlashAttention-2"
version: 3
history:
- version: 2
  date: '2026-09-18'
  note: >-
    Drops `compared_against: SOTA-083`. Nobody ran that comparison; the relation to the general rule is now carried transitively through SOTA-085, which extends it (ADR-047).
- version: 3
  date: '2026-09-18'
  note: >-
    Adds `systems-optimization`. FlashAttention-2's contribution is work partitioning and GPU occupancy for an identical result, and it is the value its line holds in common (ADR-049).
tags:
- attention-techniques
- systems-optimization
date: '2026-08-24'
source:
- LIT-106
introduced_by:
- LIT-106
extends:
- SOTA-085
summary: >-
  Dao et al. (2023), [LIT-106](../literature.d/LIT-106.md) — [ARXIV-2307.08691](https://arxiv.org/abs/2307.08691).
---

# SOTA-106: Use flash-attention-2 over original flash-attention when available

## Source

Dao et al. (2023), [LIT-106](../literature.d/LIT-106.md) — [ARXIV-2307.08691](https://arxiv.org/abs/2307.08691).

## What the second version changed

Not the algorithm. FlashAttention-2 computes the same exact attention by the
same tiled, never-materialised route ([SOTA-087](SOTA-087.md)); what it rewrites is how the
work is divided.

So it extends [SOTA-085](SOTA-085.md) as a later version of the same kernel, not a
rival to it: the exactness that lets that practice be unconditional, and the
condition in its title about hardware and compiled paths, carry over
unchanged, and this practice only says which version to run.

Three changes, and the first is the largest: the inner loop is restructured
so that far fewer of the operations are *non*-matmul. GPUs run matmul on
tensor cores at many times the rate of everything else, so a kernel spending
a noticeable fraction of its time on rescaling and bookkeeping is leaving
most of the hardware idle even when it is fully occupied. The second is
parallelising over the sequence-length dimension as well as batch and heads,
which matters exactly when batch × heads is too small to fill the GPU — long
context, small batch, the regime the kernel exists for. The third is a better
split of work between warps inside a block, cutting shared-memory traffic.

The diagnosis, the changes and the recommendation are all [LIT-106](../literature.d/LIT-106.md)'s. It
measured FlashAttention at only 25–40% of theoretical peak FLOPs/s on an
A100 and traced the gap to work partitioning rather than the algorithm; the
three changes together gave about 2× and 50–73% of peak. The record's reading
of the paper found no ablation separating them, so "the first is the
largest" is an argument from the mechanism rather than a measured share.

## So the recommendation is nearly free, with one condition

Same outputs, better occupancy: there is no accuracy argument to have and the
upgrade is a kernel swap.

The condition is the usual one for fused kernels ([SOTA-114](SOTA-114.md)) — the supported
paths are specific, and a head dimension or mask type outside them falls back
silently. The second version supports a wider set than the first, which is
part of why the recommendation is unconditional in the title, and it is still
not everything.
