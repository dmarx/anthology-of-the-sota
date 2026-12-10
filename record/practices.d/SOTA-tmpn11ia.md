---
status: Deferred
promote_when: >-
  A second documented case, from another group, of a published
  interpretability result that changed when a shortcut in its computation
  was replaced by the direct one; or an audit of interpretability libraries
  that checks their shortcut computations against direct ones and reports
  how many disagree. What would NOT meet it: general advice to test
  research code, or a correction caused by an ordinary bug that a direct
  computation would not have caught.
consensus: unassessed
consensus_note: >-
  One documented incident, reported by the authors whose figure it changed
  (LIT-tmp5kwmu). No group in the record has audited the practice or
  reported a second case. Read as of 2026-12.
title: 'Check every shortcut identity in the code that computes an interpretability statistic against the direct computation before reading its result'
version: 1
tags:
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmp5kwmu (framework) is the incident: its composition figure came
# from a library that applied a trace and eigenvalue identity to a
# Frobenius norm, and the wrong measure isolated the induction circuit
# more cleanly than the right one. Reported in its later correction.
- LIT-tmp5kwmu
introduced_by:
# The instruction is drawn from the framework paper's correction
# ("Comments & Replications", after 2021); the paper does not state it as
# advice.
- LIT-tmp5kwmu
implementations: []
summary: >-
  Elhage et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), correction. To compute composition
  scores between attention heads cheaply, a library rotated a matrix
  product inside a Frobenius norm, an identity that holds for the trace and
  for eigenvalues and not for the norm. The wrong measure responded
  specifically to an induction head's use of a previous-token head, so the
  published figure showed a cleaner circuit than the model has. A direct
  computation on a few heads would have disagreed. One incident; the
  instruction is what it teaches, not a tested practice.
---
<!-- inactive-ok-file: SOTA-439, SOTA-tmpx9tka — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpn11ia: Check every shortcut identity in the code that computes an interpretability statistic against the direct computation before reading its result

## What to do

Interpretability statistics over weights are often computed through
shortcuts: rotating a product to work on the small factor, computing on a
low-rank form, reusing an identity from one quantity for another. For each
such shortcut, compute the statistic directly for a few cases small enough
to afford it (a handful of head pairs, or one layer), and compare. Do this
before the first figure, and again whenever the shortcut code changes.

Be most suspicious when the result is clean. A statistic that picks out
exactly the circuit you expected, and nothing else, is the case where an
error that filters the signal looks like confirmation.

## Why

**The framework paper's composition figure was produced by such a
shortcut.** The paper ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md)) needed products of low-rank matrices
too large to form, and wrote a library for "strands" of matrix products.
"For several computations, there's an identity where one can transpose a
matrix product to compute it more efficiently – for example for the trace
(Tr(AB) = Tr(BA)) or eigenvalues (λ_i(AB) = λ_i(BA)). We accidentally
applied an analogous identity to accelerate computing the Frobenius norm,
possibly because the implementer applied the eigenvalue identity to
reasoning about the singular values which govern the Frobenius norm."
Instead of `‖W_Q^{h2 T} W_K^{h2} W_O^{h1} W_V^{h1}‖_F` it computed a cyclic
rotation such as `‖W_K^{h2} W_O^{h1} W_V^{h1} W_Q^{h2 T}‖_F`, which is a
different number ("Comments & Replications", correction).

**The error made the result look better.** The rotated quantity measures
"the extent to which the induction head's query is built from the same
subspace that the previous token head moved data into", which "is
specifically what an induction head should do with the previous token's
K-composition term, and so it very strongly responds to it while filtering
out other kinds of composition". The published figure showed only
K-composition, from one first-layer head, and the text said so. Corrected,
that composition is unchanged, and there is more: two of the induction
heads also read a head that attends over the last several tokens. The
authors say the bug "does impact on our interpretation" of the two-layer
section. It was found after publication.

**The same paper used a valid version of the shortcut elsewhere.** It
computes eigenvalues of the copying circuits on the small factor through
`λ(AB) = λ(BA)`, which is correct. Valid and invalid uses of the same
trick sat side by side in one analysis, which is why the check has to be
per quantity and not per library.

## Conditions

**One incident.** The evidence is a single error in one paper, reported
by its authors. It shows that the failure happens and what it can do to a
conclusion. It does not say how common it is.

**What the check catches.** A direct computation on a few cases catches a
shortcut that is wrong everywhere, as this one was. It does not catch a
shortcut that is right on small cases and wrong at scale (numerical
precision in very large products, for instance); those need a check at the
scale of use.

**It is not specific to interpretability.** Any statistic computed through
an identity has this exposure. It is filed under interpretability because
there the output is read as a picture of a mechanism, and a cleaner picture
is welcome rather than suspicious. [SOTA-439](SOTA-439.md) asks the same of a
curvature-approximation implementation, with exact cases derived from
theory rather than a direct computation, and [SOTA-tmpx9tka](SOTA-tmpx9tka.md) asks that a
linear approximation of activation patching be checked against exact
patching, the same check for an approximation rather than an identity.

## Source

Elhage, Nanda, Olsson et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), its correction to the
composition diagram, read as [NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).

## Known implementations

-
