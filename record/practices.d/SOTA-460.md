---
number: 460
status: Deferred
formerly:
- SOTA-tmpukaps
promote_when: A deployment that steers text toward a learned scorer tracks, over successive
  retrainings, the prevalence of the scorer's top features and the scorer's calibration against
  fresh outcomes, and reports whether predictive value decays as prevalence rises.
consensus: unassessed
consensus_note: Built on one natural experiment (LIT-487) and one Proposed theory (THEORY-051).
  Not assessed against the field.
title: Retrain a deployed text-quality scorer on fresh outcomes, and monitor the prevalence
  of the features it rewards, because steering toward a predictive feature can erase its predictive
  value
version: 1
tags:
- deployment-and-society
- analysis-and-evaluation
date: '2026-11-28'
source:
- LIT-487
explained_by:
- THEORY-051
---

<!-- pattern-ok-file: retired-citations THEORY-051 — Proposed; cited as the explanation this Deferred practice rests on, and named as Proposed in the body -->

# SOTA-460: Retrain a deployed text-quality scorer on fresh outcomes, and monitor the prevalence of the features it rewards, because steering toward a predictive feature can erase its predictive value

## Source

Corpus et al. (2025), [LIT-487](../literature.d/LIT-487.md).

## The practice

In [LIT-487](../literature.d/LIT-487.md), an AI writing tool on a petition platform made petitions longer, more varied
and rated better — moving them toward the profile of past successful petitions — while
outcomes stayed flat or got worse, inter-petition similarity rose 23%, and the features that
used to predict success stopped predicting it. [THEORY-051](../theory.d/THEORY-051.md) explains why: a feature predicts
success partly by being uncommon, so a tool that gives it to everyone destroys its signal.

- **Retrain the scorer on outcomes collected after deployment**, on a schedule, not once.
- **Monitor the prevalence of the features the scorer rewards**, and its calibration against
  fresh outcomes; rising prevalence with falling calibration is the decay [LIT-487](../literature.d/LIT-487.md) observed.
- **Judge the deployment by the outcome**, never by the scorer it was steered with.

## Conditions

- Any scorer learned from outcomes and then used to shape the inputs it scores.

## Why it is Deferred

Filed 2026-11-28 from the design work of luria-lora-feedback-steering (a project that labels Luria-record entries by whether later entries rest on them and steers drafting with a critic trained on that label). The decay is documented once ([LIT-487](../literature.d/LIT-487.md)) and its explanation is Proposed ([THEORY-051](../theory.d/THEORY-051.md));
whether scheduled retraining recovers the signal is untested.
