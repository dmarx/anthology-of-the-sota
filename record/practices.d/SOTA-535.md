---
number: 535
status: Deferred
formerly:
- SOTA-tmpcc84y
promote_when: >-
  A comparison in one model and one training run of residual scaling (a
  learned per-channel scale and shift on the residual stream and on each
  branch output, initialized to the identity) against a sigmoid gate on the
  attention output and against neither, at matched tokens, reporting loss,
  downstream scores and training stability, with more than one run per arm.
  What would not count: another model that ships residual scaling, or a
  result for a ReZero-style scalar on the branch alone, which LIT-708
  already found neutral and which is a different parameterisation.
consensus: unassessed
consensus_note: >-
  Not assessed against the field. One lab ships it and says it matched
  gated attention's benefit, with no numbers. The gating it claims to
  replace is SOTA-134's, which is shipped by Qwen and Kimi and rests on a
  30-variant ablation (LIT-138).
title: 'Put a learned per-channel scale and shift on the residual stream and on each branch output, as a cheaper alternative to gating attention'
version: 1
tags:
- model-architecture
- model-stability
- attention-techniques
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B) is the only source: Eq. 6 and one sentence saying it
# gives "similar benefits" to gated attention in the authors' experiments.
- LIT-867
introduced_by:
# Zyphra's earlier ZAYA1-base report (LIT-904) has an earlier form,
# with the second scale and shift on the layer's input before RMSNorm
# rather than on its output, so not the same instruction; LIT-867 is the
# first to state this one. The body cites both.
- LIT-867
implementations:
- ZAYA1-8B
summary: >-
  Zyphra (2026), [LIT-867](../literature.d/LIT-867.md). Each block computes
  α_res ⊙ x + β_res + α_out ⊙ Layer(RMSNorm(x)) + β_out, with α starting at
  ones and β at zeros, so the model can turn down parts of the residual
  stream and of each branch. 4 × L × D parameters in all. The authors say
  that in their experiments it gave "similar benefits" to Qwen's gate on
  the attention output ([SOTA-134](SOTA-134.md)) at no gating-matrix cost, and helped
  control residual-norm growth with depth. No number, size or comparison
  table is given. Deferred until one is.
---
<!-- pattern-ok-file: retired-citations LIT-904, SOTA-282 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-535: Put a learned per-channel scale and shift on the residual stream and on each branch output, as a cheaper alternative to gating attention

## What to do

In a pre-norm transformer, replace each block's residual update
`x + Layer(RMSNorm(x))` with

    x_next = α_res ⊙ x + β_res + α_out ⊙ Layer(RMSNorm(x)) + β_out

where `α_res`, `β_res`, `α_out` and `β_out` are learned vectors of the model
width, separate for the residual stream and the branch output, with each α
initialized to ones and each β to zeros, so the model starts as a plain
residual network ([LIT-867](../literature.d/LIT-867.md), §II-A3, Eq. 6). Apply it to every attention and
feed-forward block. It adds four vectors per layer, 4 × L × D parameters,
which the authors compare to LayerNorm's cost.

An earlier form is in Zyphra's ZAYA1-base report ([LIT-904](../literature.d/LIT-904.md), §IV-A,
Eqs. 6–7): the same learned per-channel coefficient and bias on the
residual stream, but the second pair applied to each layer's input before
RMSNorm instead of to its output, `x_next = α ⊙ x + b +
Layer(RMSNorm(α′ ⊙ x + b′))`. That report made the same claim without a
number, that residual scaling "achieves the same benefits as Qwen's
proposed attention gating scheme" and helps control residual-norm growth.
Neither report says whether the two placements were compared.

## Why

**The claim, which has no number.** ZAYA1-8B's report ([LIT-867](../literature.d/LIT-867.md)) says
residual scaling "lets the model downweight parts of the residual stream and
control how much prior residual information is retained", that "in our
experiments, residual scaling provides similar benefits to Qwen's attention
gating scheme ... without the parameter or FLOP overhead of an explicit
gating matrix", and that it "helps control residual-norm growth through
network depth, without observing any gradient vanishing". The report gives
no model size, token count, loss, stability measure or table for the
comparison, so neither "similar" nor "benefits" can be checked. It is one
of three architectural changes the report credits together for improved
per-parameter perplexity, again without numbers.

**Why it might work, as the record already holds it.** The gate [SOTA-134](SOTA-134.md)
recommends, a sigmoid on each head's output, is credited by its source
([LIT-138](../literature.d/LIT-138.md)) with better quality, more stable training and no attention sinks,
across 30 gating variants at 15B MoE and 1.7B dense. [LIT-138](../literature.d/LIT-138.md) credits the
nonlinearity the gate inserts between the value and output projections and
the sparsity it induces in the output, and the gate is input-dependent. A
per-channel scale fixed after training is neither nonlinear nor
input-dependent, so if the gate's benefit comes from those, residual
scaling would not reproduce it. If it comes from letting the model damp the
residual stream's growth, it might. The report does not test which.

## Conditions

**This is a lab's design choice with its reasons, not a finding**
([DP-005](../../docs/design-principles.md#dp-5)). Filed so that the claim is on record with what stands behind it,
and `Deferred` because nothing does yet.

**Learned residual scalars have been tested before, and were neutral.** A
ReZero residual, a learned scalar on the branch, was neutral against a
plain and a gated residual in a 20-layer attention-only decoder with
pre-norm kept ([LIT-708](../literature.d/LIT-708.md): +0.0032 and −0.0013 nats against the gated
baseline, inside a few noise floors, at or below 87M parameters). ReZero
used in place of normalization was worse ([LIT-711](../literature.d/LIT-711.md), via [SOTA-051](SOTA-051.md)). Residual
scaling differs: per-channel rather than scalar, a shift as well as a
scale, on the stream as well as the branch, and initialized to the identity
rather than to zero. No paper in the record tests that parameterisation.

**Its nearest relatives in the record make different claims.** [SOTA-282](SOTA-282.md)
(nGPT) also learns a per-dimension residual step, but as part of keeping
every hidden state on the unit sphere, where the step replaces the residual
add. [SOTA-051](SOTA-051.md) is about initializing an added branch at exactly zero; residual
scaling starts at the identity instead. [SOTA-134](SOTA-134.md) is the gate this would
replace, and stays the recommendation: it is the one with a published
ablation.

**Scale.** ZAYA1-8B is a 0.76B-active, 8.4B-total MoE with CCA attention and
40 layers. Whether residual scaling was tried with [SOTA-134](SOTA-134.md)'s gate as well,
rather than instead, is not said.

## Source

Zyphra (2026), [LIT-867](../literature.d/LIT-867.md) — §II-A3, Eq. 6.

## Known implementations

- ZAYA1-8B
