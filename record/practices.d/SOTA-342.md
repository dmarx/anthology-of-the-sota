---
number: 342
status: Proposed
formerly:
- SOTA-tmp7u4vf
promote_when: >-
  Adoption by independent SAE evaluations of a downstream-loss measure that
  is not normalized by zero ablation, with a demonstration beyond the
  source's one example that fraction-of-loss-recovered ranks SAEs
  differently from, or less discriminatingly than, that measure.
title: 'Report a sparse autoencoder''s fidelity as downstream loss in compute-equivalent terms, not as fraction of loss recovered against zero ablation'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-09-23'
source:
- LIT-571
introduced_by:
- LIT-571
consensus: unassessed
consensus_note: >-
  "Fraction of loss recovered" remains common in SAE papers and
  benchmarks. How widely the compute-equivalent framing has been taken up
  has not been assessed here.
implementations: []
summary: >-
  Gao et al. (2024), [LIT-571](../literature.d/LIT-571.md) — splice the SAE's reconstruction into the
  forward pass and report the resulting loss as the pretraining compute a
  model of that loss would need. Zero-ablating the residual stream is so
  destructive that "loss recovered" against it flatters any reconstruction.
  Their 16M-latent GPT-4 SAE scores 98.2% on it, and equals a GPT-4 trained
  on 10% of the compute.
---
<!-- inactive-ok-file: SOTA-tmpj7z8l, SOTA-tmpphisn — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-342: Report a sparse autoencoder's fidelity as downstream loss in compute-equivalent terms, not as fraction of loss recovered against zero ablation

## Source

Gao et al. (2024), [LIT-571](../literature.d/LIT-571.md), §4.1 and footnote 11. Read as
[NOTE-307](../notes.d/NOTE-307.md).

## The practice

- **Measure fidelity downstream.** Replace the activations with the SAE's
  reconstruction during the forward pass, and report the change in
  cross-entropy or the KL to the original output. MSE alone understates
  differences between SAEs that matter to the model
- **Do not normalize by zero ablation.** Zeroing the residual stream
  destroys the model, so almost any reconstruction "recovers" most of the
  gap. 98.2% sounds nearly lossless. It is not
- **Anchor it to something a reader can weigh.** The paper's anchor is the
  fraction of the subject model's pretraining compute that reaches the same
  loss (10% for its best GPT-4 SAE). A smaller model from the same family,
  or a mean-ablation baseline, serves the same purpose where no
  compute-loss curve is available. A mean-ablation baseline is a choice of distribution, so name it: [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md) takes the mean per template over sentences with three unrelated names, not over the task's own sentences, because the task mean still carries the information being ablated (§2.1).

The critique and the replacement are both Gao et al.'s, [LIT-571](../literature.d/LIT-571.md), which
proposed the compute-equivalent framing. Their 16M-latent SAE on GPT-4
scores 98.2% "loss recovered" against zero ablation, yet with its
reconstruction substituted into GPT-4 the language-modeling loss equals
that of a model trained on 10% of GPT-4's pretraining compute. They also
found the downstream-loss gap between SAE architectures larger than the MSE
gap (Figure 5a), which is the case for measuring downstream at all.

## Conditions

- **The compute-equivalent figure needs a scaling curve** for the subject
  model, which outside labs rarely have
- **Fidelity is not usefulness.** A faithful SAE can still fail to help on
  a task ([LIT-568](../literature.d/LIT-568.md))
- **The same rule holds for any change at the final state.** [SOTA-tmpphisn](SOTA-tmpphisn.md)
  makes the same move beyond SAEs: [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md) found changes along the
  unembedding's smallest singular directions move the logits 0.1–0.3× as
  far as random changes of equal length and the prediction several times
  as much, so a distance can rank a damaging change below harmless ones

- **Scoring circuits is the same question one level down.** [SOTA-tmpj7z8l](SOTA-tmpj7z8l.md) asks that a circuit's knockouts replace components with their mean over a named distribution rather than with zero, for the reason given here: zero is not a neutral value for a dense component.
