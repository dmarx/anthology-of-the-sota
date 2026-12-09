---
number: 275
status: Proposed
formerly:
- SOTA-tmpnjlal
consensus: unassessed
consensus_note: >-
  The choice between the two depth parameterizations is not something the
  field has been posed as a choice — the two were published separately and
  used by whoever adopted one. Nobody has surveyed which is used where, and
  this claim about how to pick is one paper old.
promote_when: >-
  A depth sweep by another group, on an architecture whose residual branch
  holds one transformation, in which the `k = 1` rule transfers and the
  `k ≥ 2` rule does not. That is the prediction with a side that has not been
  tested: the paper shows `k ≥ 2` beating `k = 1` on Transformers, and the
  claim is that branch depth is the index rather than that the tighter rule
  is always better. What would not settle it: another Transformer sweep
  confirming CompleteP-style scaling, which is the half already shown.
title: 'Pick the depth parameterization from the residual branch: a Transformer branch has more than one transformation, so it needs the stricter rule'
version: 1
tags:
- training-optimization
date: '2026-09-20'
source:
- LIT-462
introduced_by:
- LIT-462
extends:
- SOTA-144
implementations: []
summary: >-
  Zheng et al. (2026), [LIT-462](../literature.d/LIT-462.md) — Depth-muP's `α = Θ(1/√L)` is
  the rule for a one-transformation residual branch. Attention and FFN
  branches hold more than one, so Transformers need CompleteP's
  `α = Θ(1/L)`, and the looser rule measurably fails to transfer on them in
  LIT-462's GPT-2-style sweeps. It is not a general Transformer failure:
  Depth-µP's own Megatron sweep (LIT-tmpskozh) transferred the end-of-run
  optimum, and on ViTs to depth 60 it transferred (LIT-tmpre8ky).
explained_by:
- THEORY-037
---

<!-- inactive-ok-file: SOTA-144 — Proposed, and the practice this one extends: it says use CompleteP, this says which architectures need it -->
# SOTA-275: Pick the depth parameterization from the residual branch: a Transformer branch has more than one transformation, so it needs the stricter rule

## Source

Zheng et al. (2026), [LIT-462](../literature.d/LIT-462.md) — [ARXIV-2603.00541](https://arxiv.org/abs/2603.00541),
read as [NOTE-211](../notes.d/NOTE-211.md). Accounted for by [THEORY-037](../theory.d/THEORY-037.md).

## What to do

Count the linear transformations inside one residual branch of your
architecture. That number, called `k`, picks the depth rule:

| `k` | residual multiplier | published name |
|---|---|---|
| 1 | `α_l = Θ(1/√L)` | Depth-muP |
| ≥ 2 | `α_l = Θ(1/L)` | CompleteP |

A Transformer's attention and FFN branches each hold more than one
transformation, so a Transformer is always the second row. Nothing changes
again past `k = 2`, so there is no further case to work out for a deeper
branch.

This is not a preference between two competing proposals. The two rules are
the same condition evaluated at different branch depths, and applying the
`k = 1` rule to a `k ≥ 2` architecture is a mismatch rather than a
conservative choice: in a depth sweep from 4 to 256 layers the optimal base
learning rate drifts under `k = 1` and holds under `k ≥ 2`, for
Muon-Kimi-AdamW, Muon-AdamW, Shampoo-AdamW and Sophia alike.

The rule originates in [LIT-462](../literature.d/LIT-462.md), which derives one muP spectral condition for
joint width-depth scaling, gets Depth-muP and CompleteP back as its `k = 1`
and `k ≥ 2` cases, and so makes branch depth the thing that picks the rule.
The sweep above is its head-to-head (Figure 2, GPT-2-style models on
OpenWebText at 300M tokens per run): the `k = 1` condition shifts the optimal
learning rate as depth grows and the `k ≥ 2` condition does not, which is the
evidence for the second row being the Transformer's.

## Why it is a structural question and not an empirical one

Under muP each update is deliberately as large as stability allows, so when a
branch holds two weights the term in which *both* moved in one step is the
same order as the terms in which one did. Constraining that cross term is
what tightens the multiplier. A branch with one weight has no such term, so
its constraint set is genuinely looser. [THEORY-037](../theory.d/THEORY-037.md) holds the
derivation.

## Conditions

- **`Proposed`, and at 300M tokens per run.** The depth sweep is deep and
  short. Nothing here speaks to whether the choice still pays over a
  realistic token budget.
- **The margin at realistic depth is smaller than the theory suggests, and
  the authors say so.** In their §5.4, standard parameterization *appears* to
  transfer across depth for Muon-Kimi-AdamW; they attribute it to moderate
  depths and to LayerNorm and QKNorm masking the scaling pathology, and
  removing LayerNorm makes SP break. Modern normalization is already
  absorbing some of what the parameterization is for.
- **Only one side of the prediction is tested.** The claim is that branch
  depth is the index. What is shown is `k ≥ 2` beating `k = 1` on
  Transformers. The other side has one measurement, from Depth-µP's own
  authors: on one-layer residual MLPs on CIFAR-10 (width 256, Adam, five
  seeds, training loss), [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md)'s 1/√L rule holds the optimal learning
  rate, and a 1/L multiplier without learning-rate scaling shifts it with
  depth and trains worse. That is `k = 1` beating `k ≥ 2` on a
  one-transformation architecture, at small scale and by the rule's
  proponents. Whether it meets `promote_when` is a decision for this
  document's reviewer, not a consequence of filing the paper.
- **The `k = 1` rule is also a learning-rate rule.** Under Adam, Depth-µP
  scales the hidden learning rate by 1/√L as well as the branch
  ([LIT-tmpskozh](../literature.d/LIT-tmpskozh.md), Table 1); the multiplier alone shifts the optimum.
- **The Transformer failure is one setup's.** [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md)'s Megatron sweep
  (8–128 layers, about 4B tokens) found the 1/√L rule transferring the
  end-of-run optimum but not the mid-run one, and its authors call it
  brittle. [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md) ran it on ViTs to depth 60 and it transferred.
- **Branch depth must be well defined.** An architecture with parallel
  attention and FFN, or with different branch depths at different blocks, is
  not covered.
- **The derivation is a deep linear residual MLP, one step, one example**,
  generalized under assumptions stated in an appendix.

## Relation to the neighbours

[SOTA-144](../practices.d/SOTA-144.md) says to use CompleteP so one sweep serves deeper models.
This says *which architectures need it and why*, and that the alternative
fails on Transformers specifically — which `SOTA-144` does not claim, because
[LIT-150](../literature.d/LIT-150.md) compared CompleteP against muP rather than against Depth-muP.
Declared as `extends`.
