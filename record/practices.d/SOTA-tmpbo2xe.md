---
status: Deferred
promote_when: >-
  An experiment that varies δ in diagonal AdaGrad, zero included, and
  reports test error and the size of the first steps on rare coordinates,
  on a sparse problem of the kind SOTA-tmpxfh72 covers, with more than one
  run. A comparison of δ added outside the root against δ added inside it
  would settle the placement half. What would not satisfy it: a library
  default, or a sweep of Adam's ε, which is a different optimizer whose
  accumulator forgets.
consensus: unassessed
consensus_note: >-
  Nobody in the record has measured it, including the paper that states it
  (LIT-tmp5q4ao), which never varies δ. Not assessed.
title: "In diagonal AdaGrad's mirror-descent form, add δ outside the root of the accumulator and keep it small or zero"
version: 1
tags:
- training-optimization
date: '2026-12-10'
source:
# LIT-tmp5q4ao states the instruction (§1.1) and supplies the only support
# for it, which is analytical: the mirror-descent bound holds for any
# δ ≥ 0, and the dual-averaging bound needs δ at least the largest gradient
# coordinate. No experiment varies δ.
- LIT-tmp5q4ao
introduced_by:
- LIT-tmp5q4ao
implementations: []
summary: >-
  Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md). AdaGrad's metric is
  δI + diag(√Σg²), so δ is added to the root, and the paper says "in
  practice δ can be set to 0". Its mirror-descent bound holds for any
  δ ≥ 0; its dual-averaging bound needs δ ≥ max_t ‖g_t‖∞. No experiment
  varies δ, so the instruction is the analysis and an assertion, held
  until somebody measures it.
---
<!-- inactive-ok-file: SOTA-tmp17tv3, SOTA-tmpxfh72 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpbo2xe: In diagonal AdaGrad's mirror-descent form, add δ outside the root of the accumulator and keep it small or zero

## What to do

In the per-coordinate step of [SOTA-tmpxfh72](SOTA-tmpxfh72.md), the denominator is
δ + √(Σ_t g²_t,i): δ is added to the root, not to the sum under it. With
the composite mirror-descent update (plain AdaGrad, or AdaGrad-FOBOS), keep
δ small or set it to zero. Under dual averaging, which [SOTA-tmp17tv3](SOTA-tmp17tv3.md)
recommends for sparse models, the analysis asks for the opposite (below).

## Why

**The paper's form.** [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) defines the diagonal metric as
H_t = δI + diag(G_t)^½ "for some small fixed δ ≥ 0 (specified later, though
in practice δ can be set to 0)" (§1.1, Eq. 5). Without a regularizer the
mirror-descent step is x_t+1,i = x_t,i − η g_t,i / (δ + s_t,i). The point of
the method is that a coordinate whose gradient has been quiet takes a large
step when it is next touched ("the learner should 'take notice'", §1), and
a large δ flattens exactly those steps toward a global rate.

**The mirror-descent bound does not need δ.** The gradient-norm term is
bounded "for any δ ≥ 0" (§3, Eq. 13), and the mirror-descent half of
Theorem 5 has no δ in it. So δ = 0 costs nothing in the analysis of that
form. A coordinate whose accumulated gradient is zero has a zero gradient
by definition, so the division is never 0/0 there in exact arithmetic.

That is the whole of the support, and it is analysis. The paper never
varies δ in §6 and does not say what value its experiments used.

## Conditions

**Not for dual averaging.** The dual-averaging half of Theorem 5 requires
δ ≥ max_t ‖g_t‖∞ and adds (δ/η)‖x*‖²₂ to the bound (§3), so there the
analysis wants δ at least as large as the largest gradient coordinate, and
pays for it. The experiments that support [SOTA-tmp17tv3](SOTA-tmp17tv3.md) ran dual averaging
with a δ the paper does not report.

**A different optimizer argues the other way.** [SOTA-002](SOTA-002.md) says Adam's
ε = 10⁻⁸ is "the one whose default is most often wrong", and that a larger
one stops rare parameters taking enormous steps under mixed precision. That
is Adam, with an exponentially forgetting second moment, in low precision,
and it is not measured there either. The two instructions are not in
contradiction, since AdaGrad's accumulator never shrinks and so a
coordinate's large steps come only at its first appearances. They are two
unmeasured choices pointing opposite ways about the same kind of floor,
which is why this one is held rather than asserted.

**Inside or outside the root** is not compared anywhere in the record.
Outside is the form the analysis uses.

## Source

Duchi, Hazan and Singer (2011), [LIT-tmp5q4ao](../literature.d/LIT-tmp5q4ao.md) — JMLR 12, 2121–2159.

## Known implementations

-
