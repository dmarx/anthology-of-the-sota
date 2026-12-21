---
number: 493
status: Proposed
formerly:
- SOTA-tmp32kcl
promote_when: >-
  A comparison at matched model, data and tokens of the Sinkhorn-balanced
  update against Adam(W) on the embedding, output head and any n-gram
  tables, reporting loss and downstream benchmarks as numbers with more
  than one seed per arm, and the optimizer memory each used. A comparison
  that also includes a row-wise normalized update (Adafactor- or
  Adam-mini-style) would say whether the column step is what matters.
  What would not satisfy it: another model that ships the update, or a
  memory saving alone, which is arithmetic and not in doubt.
consensus: unreplicated
consensus_note: >-
  One lab, one model: DeepSeek-V4.1-Flash (LIT-877), which says the update
  "empirically outperform[s] Adam" and shows no comparison. The
  Sinkhorn-balanced update for linear layers it extends (SinkGD, Scetbon
  et al. 2025) is not in the record. The paper itself leaves the
  comparison with other row- and column-normalized updates "as a future
  direction".
title: 'Update the token embedding, output head and n-gram tables with a Sinkhorn-balanced momentum update instead of Adam, keeping one optimizer buffer instead of two'
version: 1
tags:
- training-optimization
- distributed-optimization
date: '2026-12-10'
source:
# LIT-877 (§2.5, Algorithm 1, §4.2.2) gives the algorithm, its
# hyperparameters, the memory motive, and the unquantified claim that it
# beat Adam. It is the only evidence.
- LIT-877
introduced_by:
# Sinkhorn balancing of the update comes from SinkGD (Scetbon et al., 2025,
# not in the record), which applied it to linear layers. Applying it to
# embeddings, the output head and n-gram tables in place of Adam is
# LIT-877's.
- LIT-877
extends:
- SOTA-121
implementations:
- DeepSeek-V4.1-Flash (token embedding, output head, 196B of Engram tables)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §2.5. Muon leaves the embedding and output
  head to Adam, which keeps two state buffers per parameter. With 196B of
  n-gram table parameters that cost became the reason to change. Take
  Nesterov momentum, then alternately normalize its rows and columns to
  unit RMS (11 steps), and scale the learning rate as Muon does. One
  buffer, and the paper says it beat Adam, without a number.
---
<!-- pattern-ok-file: retired-citations SOTA-326 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-493: Update the token embedding, output head and n-gram tables with a Sinkhorn-balanced momentum update instead of Adam, keeping one optimizer buffer instead of two

## What to do

For the large lookup matrices that Muon does not cover (the token
embedding, the output head, and n-gram embedding tables such as
[SOTA-326](SOTA-326.md)'s), replace Adam with [LIT-877](../literature.d/LIT-877.md)'s Algorithm 1:

1. Nesterov momentum on the gradient, with Muon's coefficient (0.95).
2. Zero the rows of the momentum whose ℓ2 norm is at most τ = 10⁻³ times
   the mean row norm.
3. Alternately normalize every row and every column to unit ℓ2 norm, an
   odd number of times (K = 11), so that the last step is a row step.
4. Multiply by √n, where n is the hidden dimension, so each row has unit
   RMS. Rows are tokens or n-gram identities; columns are hidden features.
5. Scale the learning rate by the same factor Muon uses to match Adam's
   update size (γ = 0.18).

No weight decay on these matrices. The n-gram tables keep a 5× learning
rate, as in Engram.

This extends [SOTA-121](SOTA-121.md), whose Muon recipe keeps embeddings, the head and
other non-matrix parameters on AdamW. It replaces that AdamW exception for
the three lookup matrices and reuses Muon's momentum coefficient and RMS
factor; the rest of [SOTA-121](SOTA-121.md)'s recipe, including AdamW for normalization
weights and biases, is unchanged.

## Why

**Memory first.** [LIT-877](../literature.d/LIT-877.md) says plainly why it changed the optimizer:
"applying Adam to the newly introduced Engram parameters substantially
increases the optimizer-state memory footprint". Adam keeps a first- and a
second-moment buffer per parameter; this update keeps only the momentum,
"like Muon". On V4.1-Flash's 196B of table parameters, plus the
embedding and head, that halves the optimizer state on those matrices.

**Quality is asserted.** The same paragraph says the update is
"empirically outperforming Adam". There is no curve, table or number, and
the paper does not say at what scale or for how long the comparison ran.

**Why two-sided normalization might suit these matrices.** [LIT-877](../literature.d/LIT-877.md)'s
argument is structural: each row of an embedding or table update is one
token or n-gram, each column one feature, and Sinkhorn balancing
"approximately equalizes the row-wise and column-wise RMS of the update
matrix". It is a diagonal scaling on both sides, between Adam's per-entry
scaling and Muon's full orthogonalization (the class [SOTA-165](SOTA-165.md) recommends
for hidden matrices). The paper places it beside Adafactor's factored
normalization and Adam-mini's row-wise normalization of embeddings and
says the strategies "may differ in optimization performance and
communication overhead", which it leaves for future work.

## Conditions

- **One claim in words, from one lab.** The only evidence is [LIT-877](../literature.d/LIT-877.md)'s
  sentence. Nothing separates the update's quality from the memory it saves
- **Untested against the nearer alternatives.** The paper's own comparison
  is with Adam. Row-wise normalized updates (Adam-mini, Adafactor) also
  cut the second-moment state and are not compared
- **Rows that get no gradient get no update.** The masking step zeroes any
  row whose momentum is near zero, so a token or n-gram that no recent
  batch has read is left alone. The paper gives this as a numerical
  safeguard. It also means the update does not move rarely read rows,
  which matters most for hashed tables with millions of rows
- **No weight decay comes with it.** V4.1 applies no decay to the token
  embedding and head under this update, while its AdamW parameters are
  decayed at 0.1 (§4.2.2). [SOTA-121](SOTA-121.md) keeps the embedding and head on an
  Adam-style update and does not say whether to decay them. Whether any
  gain comes from the update or from dropping decay is not separated
- **Frontier scale.** 552B backbone, 45T tokens, one run

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), §2.5 (Algorithm 1) and §4.2.2.

## Known implementations

- DeepSeek-V4.1-Flash
