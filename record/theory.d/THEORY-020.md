---
number: 20
status: Active
formerly:
- THEORY-tmp7jm1a
title: 'Layer importance is not uniform with depth: middle layers tolerate deletion and reordering, the first and last do not'
version: 1
tags:
- model-architecture
date: '2026-09-17'
source:
- LIT-417
explains: []
summary: >-
  Lad et al. (2024), [LIT-417](../literature.d/LIT-417.md) — deleting a layer outright, or swapping two
  adjacent ones, at inference and without fine-tuning, leaves 72-95% of top-1
  predictions unchanged. The degradation is localized rather than uniform: the
  first and last layers are fragile, the middle is not, and swapping hurts
  less than dropping. Measured layer by layer across four GPT-2 and four
  Pythia models and confirmed on HellaSwag, ARC-Easy and LAMBADA. Robustness
  grows with depth, so it is not a small-model artifact.
---

<!-- inactive-ok-file: SOTA-tmpjhp18, THEORY-023 — Proposed, and named here precisely
     to say the framework is weaker than this measurement. That is the
     reason the two are separate documents. -->

# THEORY-020: Layer importance is not uniform with depth: middle layers tolerate deletion and reordering, the first and last do not

## Source

Lad et al. (2024), [LIT-417](../literature.d/LIT-417.md) —
[ARXIV-2406.19384](https://arxiv.org/abs/2406.19384).

## What was actually shown

**The intervention is crude on purpose.** Delete a layer from the forward pass
entirely, or swap two adjacent layers, at inference time, with no fine-tuning
and no repair. Applied to **every** layer in turn, across four GPT-2 and four
Pythia models, scored two ways: KL divergence between the intervened and
nominal output distributions, and the fraction of top-1 predictions that stay
the same.

This is the experiment [LIT-417](../literature.d/LIT-417.md) ran, layer by layer, and the findings below
are its: 72-95% top-1 retention overall, with the damage concentrated at the
first and last layers.

**Models retain 72-95% of their top-1 predictions.** For an architecture whose
every layer is trained in place, in sequence, that is the result worth
starting from.

**But the average conceals the finding.** Degradation is **not uniform with
depth**. Interventions on the early and final layers cause the most damage;
the middle is robust to both deletion and to minor reordering. The same shape
appears on HellaSwag, ARC-Easy and LAMBADA, so it is not an artifact of the
distributional metrics.

**Swapping hurts less than dropping**, in the middle. So for those layers even
the *order* is partly negotiable, which is a stronger claim than redundancy:
a layer that can be moved is not merely duplicating a neighbour, it is doing
something whose position in the sequence is not what makes it work.

**Robustness increases with the number of layers — counted in layers, not
as a share of depth.** Deeper models tolerate more layers removed, which
rules out the reading that this is small-model slack. [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md) finds
Llama2 7B, 13B and 70B losing accuracy on nearly one curve when plotted
against the *fraction* of layers skipped (read from its Figure 12), so the
tolerated share did not grow from 7B to 70B. Under a different selection
rule it did: [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) removed Llama-2 layers by how little each turns
the hidden state, and at 25% removed its five-task average kept about 71%
of its above-chance accuracy at 7B, 84% at 13B and 80% at 70B (its Table 8,
which has transcription errors in the 70B rows; the record's arithmetic in
[NOTE-tmpniwa2](../notes.d/NOTE-tmpniwa2.md)), so whether the tolerated share grows with size is open,
and nothing compares the two rules at matched size.

**What could have come out the other way.** A transformer trained end to end
in a fixed order had every opportunity to be brittle to both interventions at
every depth, and it is brittle — at exactly two places. The negative result
across the middle is what makes the positive result at the ends interpretable.

## Where the sensitivity is argued to come from

For the first layer the paper gives a structural reason rather than an
empirical one, and it is worth separating from the measurement. The first
layer is the only one mapping from the embedding basis into the residual
stream, and it is a function of the current token alone; ablating it leaves
the rest of the network "blind to the instant context and thrown off
distribution". On that reading the first layer is an extension of the
embedding rather than a layer, which would explain why it behaves unlike
every layer after it.

That is an argument, not a measurement, and it is the entry point to the
four-stage framework — which the record files separately and at a weaker
status, as [THEORY-023](THEORY-023.md).

## What this does not say

**It does not say the middle layers are useless.** 72-95% retention is a large
loss at the top of that range and an enormous one at the bottom, measured on
top-1 agreement rather than on task quality. "Robust" here means degrades
gracefully, not free.

**It is not a pruning result and does not license one.** No practice is filed
from it, deliberately. Deleting a layer at inference to measure sensitivity
and deleting one to ship a smaller model are different claims: the second
needs a quality target, a comparison against a pruning method that repairs
what it removes, and a measured saving. Two pruning papers have since run
thin versions of each, and neither changes the refusal. [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) drops
the layers whose input and output are most alike (a deep block, 9 of 32 in
Llama2-7B) with no repair, keeps 93% of MMLU above chance, and measures
1.19× throughput once, on a quantized model; its baselines are copied from
another paper, and summarisation collapses to near zero at that ratio.
[LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) removes a contiguous deep block and heals it with QLoRA on
164M–328M tokens: Llama-2-70B keeps MMLU to about 40% of layers removed,
but GSM8K falls from the first layer removed, held-out loss rises
throughout, and nothing is timed. Both find the last layer fragile, and
both put the most removable block in the deep half rather than the middle.
This document is not an argument for a pruning practice, and none rests on it. The record files the instruction those two papers support as [SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md), at `Proposed` and limited to short-answer use, because what survives deletion is short-answer recall; the evaluation that shows it is [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md).

**Aggregate, not per-token.** The paper's own limitation: the pattern
describes aggregate trends, and individual tokens may take different paths
through the network.

**Five families, one corpus.** Pythia, GPT-2, Qwen 2.5, LLaMA 3.2 and Phi,
124M to 6.9B, on a million tokens of the Pile — and the layer-by-layer
intervention grids are GPT-2 and Pythia. Whether the shape survives at the
scales the practice registry mostly advises on is untested here. [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md),
from a different group, finds the same shape on Llama2 7B to 70B, Mistral-7B
and BERT-Large — frozen, one run per point, every value read from a plot,
and only skipping at 70B. The paper does not isolate what drives the model-specific differences it does see.
