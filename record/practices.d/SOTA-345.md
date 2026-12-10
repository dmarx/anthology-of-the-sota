---
number: 345
status: Active
formerly:
- SOTA-tmpzz4sk
title: 'Probe language-model activations with logistic regression on the raw activations, and credit sparse-autoencoder probes only against that baseline under validation-based selection'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-09-23'
source:
- LIT-568
introduced_by:
- LIT-568
consensus: unreplicated
consensus_note: >-
  One group's paper, but a large comparison across 113
  datasets, two model families, and the conditions where SAEs were expected
  to help. It overturns earlier positive results, including its authors'
  own. The case against SAE probes has not been independently re-run.
implementations: []
summary: >-
  Kantamneni et al. (2025), [LIT-568](../literature.d/LIT-568.md) — across 113 datasets, adding
  SAE-latent probes to a toolkit of raw-activation probes, choosing per task
  by validation AUC, changes test AUC by −0.003. It does not help under data
  scarcity, class imbalance, label noise or shift. Reported SAE wins came
  from baselines denied the same pooling or selection. Use logistic
  regression on activations, and hold any SAE method to it.
---
<!-- inactive-ok-file: SOTA-tmp43za8, SOTA-tmpi6294 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-345: Probe language-model activations with logistic regression on the raw activations, and credit sparse-autoencoder probes only against that baseline under validation-based selection

## Source

Kantamneni et al. (2025), [LIT-568](../literature.d/LIT-568.md). Read as [NOTE-309](../notes.d/NOTE-309.md).

## The practice

- **Default to logistic regression on the residual stream**, at the layer
  where it probes best (layer 20 of Gemma-2-9B's 42, in the paper). It is
  the paper's reference baseline, and SAE latents added nothing to a
  toolkit built around it
- **Do not switch to SAE probes for the hard cases.** Few examples,
  imbalanced classes and noisy labels were where the interpretable basis
  was expected to help, and it did not
- **When claiming an SAE-based result, give the baseline the same
  affordances.** Pool raw activations across tokens (attention pooling) if
  the SAE probe pools, and choose among methods on validation data, never
  on test. Both of this paper's apparent SAE wins disappeared under those
  rules

The recommendation comes from Kantamneni et al., [LIT-568](../literature.d/LIT-568.md), who added SAE
probes to a toolkit of raw-activation probes and let validation AUC choose
per task. On Gemma-2-9B layer 20 across 113 datasets, SAE probes were chosen
for 14 tasks and changed mean test AUC by −0.003 ± 0.002 (Figure 4); under
data scarcity, class imbalance and label noise there was no average gain at
any setting, and under covariate shift SAE probes generalized worse. Their
multi-token SAE win rate fell from 19.6% against a last-token baseline to
8.7% against an attention-pooled one, and the result held on Llama-3.1-8B
with Llama Scope SAEs.

## Conditions

- **Binary probing with linear heads, on Gemma-2 and Llama-3.1.** It does
  not rule out SAEs for circuit analysis, steering or unlearning
- **Public SAEs.** A better SAE could change the result, though eight
  architectures over two years moved it less than the spread

For circuit analysis see [SOTA-tmpi6294](SOTA-tmpi6294.md), where SAE features are easier to read than neurons but carry less of the behaviour than their error terms do.

The first such result in the record, [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md), ablated the SAE features a human judged irrelevant in a classifier's circuit, and lifted worst-group accuracy on a gender-confounded Bias in Bios split from 24.4 to 76.0 on Pythia-70M, where ablating neurons reached 41.5. A probe on 20 hand-chosen concept directions came within 9 points on Pythia (67.7) and beat it on Gemma-2-2B until the head was retrained (86.7 against 50.0). It did not run this practice's baseline, a probe on raw activations given the same human prior. One dataset, single runs.

[SOTA-tmp43za8](SOTA-tmp43za8.md) files that classifier edit (SHIFT) as a practice of its own, at Proposed, with this practice's baseline named in its promotion condition.
