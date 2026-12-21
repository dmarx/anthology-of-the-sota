---
number: 515
status: Deferred
formerly:
- SOTA-tmp9np00
promote_when: >-
  A parameter-matched and FLOP-matched comparison of an MLP router (with or
  without mixing in the previous layer's router state) against a linear
  router in the same top-1 MoE with no shared expert, reporting held-out loss
  or downstream scores at the end of training, not only load balance, with
  the sizes, token counts and more than one run per arm. To bear on
  SOTA-149 as well, the same comparison with a top-k, shared-expert arm.
  What would not count: another model that ships the router, or a balance
  curve alone, since both routers in LIT-867's one plot reach balance.
consensus: unassessed
consensus_note: >-
  Not assessed against the field. One lab ships this design and credits it
  to internal ablations whose numbers are not reported. The labs SOTA-149's
  consensus note counts run several routed experts plus a shared one, the
  opposite configuration; whether any of them tried a nonlinear router is
  not recorded. Adoption either way is not evidence (DP-005).
title: 'For top-1 expert routing without a shared expert, route with a small MLP over a down-projected state mixed with the previous layer''s router state, not a linear router'
version: 1
tags:
- model-architecture
- model-stability
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B) is the only source: one balance plot at 1.8B (Figure 4)
# comparing the MLP router with a linear one, and claims of parameter- and
# FLOP-matched ablations with no numbers.
- LIT-867
introduced_by:
- LIT-904
implementations:
- ZAYA1-8B
summary: >-
  Zyphra (2026), [LIT-867](../literature.d/LIT-867.md). ZAYA1-8B routes each token to one of 16 experts,
  with no shared expert, through a router that down-projects the residual to
  256 dimensions, mixes in the previous layer's router state, and scores
  experts with a three-layer MLP. The authors say parameter-matched
  ablations favour spending parameters on this router over experts or
  attention, and that it makes top-1 beat higher top-k and makes a shared
  expert unnecessary. None of that has a number in the report. The one
  measurement is load balance at 1.8B: the MLP router reaches near-uniform
  load in roughly 300 steps, the linear router in roughly 1,000 (read from
  a plot). Deferred until a quality comparison is published.
---
<!-- pattern-ok-file: retired-citations LIT-904, SOTA-148 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-515: For top-1 expert routing without a shared expert, route with a small MLP over a down-projected state mixed with the previous layer's router state, not a linear router

## What to do

If you build a mixture-of-experts layer that sends each token to a single
expert and has no always-on shared expert, replace the linear router with
the one ZAYA1-8B describes ([LIT-867](../literature.d/LIT-867.md), §II-A2, Eqs. 1–5):

1. Down-project the residual input to a small router dimension (R = 256
   against d = 2048 in ZAYA1-8B).
2. Add the previous layer's router representation, scaled by a learned
   coefficient (exponential depth averaging, a variant of depth-weighted
   averaging).
3. Score the experts with a three-layer GeLU MLP on the RMS-normalized
   result, then softmax.
4. Pick the expert by top-1 over the scores plus a balancing bias, as in
   [SOTA-148](SOTA-148.md).

The MLP works in the 256-dimensional latent, so the parameters and FLOPs it
adds are small next to an expert.

The router predates ZAYA1-8B. Zyphra's ZAYA1-base report ([LIT-904](../literature.d/LIT-904.md),
§IV-A, Eqs. 2–5) first described it in this form, down-projection to 256,
Exponential Depth Averaging, a three-layer GeLU MLP and a top-1 balancing
bias, in a model trained with top-1 routing and no residual expert, and
made the same claims without numbers: that it significantly improves MoE
performance, that parameter-matched ablations favour it for marginal
parameters, that top-1 beat higher top-k in FLOP-matched experiments with
it, and that it makes a residual expert unnecessary.

## Why

**The authors' reasons, which are claims without numbers.** ZAYA1-8B's
report ([LIT-867](../literature.d/LIT-867.md)) says that in its experiments the MLP router with depth
averaging "improve[s] MoE performance" and makes balancing and expert
specialisation easier; that "parameter-matched ablations show that the
router is a strong target for marginal parameters compared with the experts
or attention"; that "FLOP-matched experiments also favored top-1 over
higher top-k when using the ZAYA1 router"; and that the router's
specialisation makes a shared ("residual") expert unnecessary. The report
gives no model size, token count, loss or table for any of these
comparisons. Its hypothesis for the top-1 result is that a more expressive
router makes more confident choices, so extra experts in parallel add
little, and it reports lower per-token routing entropy than linear routers,
also without a number.

**The one measurement is load balance.** Figure 4 of [LIT-867](../literature.d/LIT-867.md) plots
normalized router-load entropy, averaged over MoE layers, for the first
1,000 steps of a 1.8B experimental model, with a linear router and with the
MLP router plus depth averaging. Read from the plot, so approximate: the
linear router collapses to an entropy of about 0.1 within the first 50
steps and climbs back to about 0.95 by step 400, reaching the 0.99
threshold near step 1,000; the MLP router dips only to about 0.65 and
crosses 0.99 by about step 300. One run per arm, shaded bands whose meaning
the caption does not give. Both routers end balanced. The plot shows the
MLP router gets there faster and with a shallower collapse, which the
authors connect to faster recovery after shifts in the data mixture. It
says nothing about loss.

## Conditions

**This is a lab's design choice with its reasons, not a finding**
([DP-005](../../docs/design-principles.md#dp-5)). It is filed so that a reader who meets the ZAYA1 router knows what
was claimed for it and what was shown, and `Deferred` says the second is
not yet enough to recommend it.

**It is the opposite configuration to [SOTA-149](SOTA-149.md), and does not contest it.**
[SOTA-149](SOTA-149.md) recommends many small experts with several active and an always-on
shared expert, on Dai et al.'s ablations. ZAYA1-8B uses top-1 of 16 with no
shared expert, and credits the router for making both unnecessary. Because
the router changed in the same step as the routing scheme, and no arm with
a shared expert is described, nothing in [LIT-867](../literature.d/LIT-867.md) measures [SOTA-149](SOTA-149.md)'s claim.
The instruction here is scoped to the configuration ZAYA1-8B chose; whether
the router also helps a top-k, shared-expert MoE is untested.

**What is not separated.** The MLP and the depth averaging are introduced
together, and Figure 4 compares only the pair against a linear router. The
balancing bias is updated by AdamW on the load error rather than
DeepSeek's fixed step (see [SOTA-148](SOTA-148.md)), which the authors also credit with
faster, more stable balancing, again without a number.

**Scale.** The plot is a 1.8B model over 1,000 steps. ZAYA1-8B itself is
0.76B active and 8.4B total, 40 layers, 16 experts.

## Source

Zyphra (2026), [LIT-867](../literature.d/LIT-867.md) — §II-A2, Eqs. 1–5, Figure 4.

## Known implementations

- ZAYA1-8B
