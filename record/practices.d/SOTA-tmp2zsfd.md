---
status: Deferred
promote_when: >-
  The procedure run on models deeper than two layers, or with MLPs, by a
  group that reports each order's marginal loss with variance across seeds
  and checks it against another way of removing the same paths (running
  the expanded equations directly on a model small enough to allow it).
  What would NOT meet it: another two-layer attention-only model reporting
  that virtual heads matter little, which is the result already held.
consensus: unassessed
consensus_note: >-
  One group, one run, one model (LIT-tmp5kwmu), and the values are in a
  figure the record has not read. Nobody in the record has used or
  questioned the procedure. Read as of 2026-12.
title: "To measure what virtual attention heads contribute, freeze the attention patterns and remove path orders by rerunning on recorded head outputs, reading each order's marginal loss"
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
date: '2026-12-10'
source:
# LIT-tmp5kwmu (framework) gives the algorithm and runs it once, on its
# two-layer attention-only model, finding second-order virtual heads of
# "pretty small marginal effect".
- LIT-tmp5kwmu
introduced_by:
- LIT-tmp5kwmu
implementations: []
summary: >-
  Elhage et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), "Term Importance Analysis". Virtual
  attention heads, the V-composition of two or more heads, exist only in
  the expanded equations and cannot be zeroed directly. Run the model once
  to record attention patterns, then repeatedly with those patterns frozen,
  each time feeding in the head outputs saved on the previous run; run n
  keeps paths of order below n, and differences in loss give each order's
  marginal effect. Run once, on one two-layer toy model; says nothing about
  Q- or K-composition.
---
<!-- inactive-ok-file: SOTA-tmpfb42i, SOTA-tmpn11ia — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp2zsfd: To measure what virtual attention heads contribute, freeze the attention patterns and remove path orders by rerunning on recorded head outputs, reading each order's marginal loss

## What to do

To ask whether paths through two or more heads in series (V-composition,
"virtual attention heads") matter, ablate them by order rather than one at
a time:

1. Run the model and save every attention pattern.
2. Run it again with every pattern forced to the saved one. Instead of
   adding each head's output to the residual stream, save it and add zero.
   Record the loss. Only the direct path from embedding to unembedding is
   left.
3. Run it again with the patterns frozen, and add to the residual stream,
   in place of each head's output, the output saved for that head on the
   previous run. Record the loss.
4. Repeat step 3. On each run the head outputs were computed from a
   residual stream that held one order fewer of head paths, so the run
   contains paths through at most one more head than the last.

The difference between successive losses is the marginal effect of paths
of that order. Read the second and higher orders against the first.

## Why

**The term cannot be ablated where it is computed.** A virtual head is a
term `(A^{h2} A^{h1}) ⊗ (W_OV^{h2} W_OV^{h1})` that appears only when the
layers are multiplied out ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), "Virtual Attention Heads"). No
activation holds it, so it cannot be multiplied by zero. Running the
expanded model directly "would be horribly slow, and get exponentially
worse as we considered deeper models". Rerunning with recorded outputs
removes all terms above an order at the cost of one forward pass per order.

**Freezing the patterns is what isolates V-composition.** With attention
patterns fixed, an attention-only model is linear in its inputs and splits
into a sum of paths, and only the OV side of each head changes between
runs. The paper says so: "freezing the attention patterns to ground truth
is what makes this ablation only target V-composition".

**Aggregates can matter where each term does not.** The framework paper
had set virtual heads aside because no pair of heads showed significant
V-composition, and ran this to check that "while every individual virtual
attention head wasn't important, they matter in aggregate" was not the
case. In its two-layer model the second-order terms had "a pretty small
marginal effect" ("Term Importance Analysis"), and it concludes that the
direct path and the individual head terms are what to study in such
models. The composition scores that first set virtual heads aside came
from the figure later corrected for a bug ([SOTA-tmpn11ia](SOTA-tmpn11ia.md)); this ablation
does not use those scores, so it is the part of the argument that the
correction leaves standing. The concern behind the check is the one [SOTA-tmpfb42i](SOTA-tmpfb42i.md) states for
components: what is small one at a time can be large together.

## Conditions

**One run, one toy model, values unread.** The procedure was run once, on
one two-layer attention-only transformer with no MLPs. The losses are in a
figure that the record's reading of the paper could not extract, so the
size of "pretty small" is not known here. The paper expects virtual heads
"may very well be more important" in larger models and did not test it.

**It says nothing about Q- or K-composition.** The paper states it plainly:
higher-order OV terms not mattering "only rules out V-Composition as
important". Composition through queries and keys, which is how its
induction heads work, lives in the frozen patterns and is untouched. The
paper says variants "could also be used to isolate Q- or K-composition" and
gives none.

**Step 2 is a zero ablation of every head.** The first-order baseline is
the model with all head outputs replaced by zero, which pushes later
layers' inputs far from anything seen in training. Freezing the patterns
keeps the attention from reacting to that, but in a model with layer norm
the normalization still sees the changed residual stream. The paper's
models fold layer norm into the weights "up to a variable scaling", and it
does not say whether that scale is frozen too. If it is recomputed, the
orders are not cleanly separated. This is a reading of the method, not a
measured problem.

**MLPs are outside it.** The algorithm is stated for attention-only models.
With MLPs, a head's output passes through a nonlinearity before later heads
read it, and the order of a path is no longer the count of heads on it.
How to extend the procedure is not given.

## Source

Elhage, Nanda, Olsson et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), read as [NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).

## Known implementations

-
