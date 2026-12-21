---
number: 519
status: Proposed
formerly:
- SOTA-tmpa0efl
promote_when: >-
  An RL run with a separate rollout engine that trains the same recipe with
  and without the matched FP32 operation set, and reports both the
  engine–trainer agreement (KL or correlation of per-token probabilities)
  and the training outcome of each arm: divergence, gradient-norm spikes,
  final accuracy, over more than one seed. A comparison with uniform FP16,
  the alternative LIT-867 says it tried, would settle which fix to prefer.
  What would not satisfy it: another plot of agreement in the final
  configuration alone, or a report that lists the operations it promoted
  without an arm that did not.
consensus: unreplicated
consensus_note: >-
  One report in the record, ZAYA1-8B (LIT-867), with one quantified number,
  and that number is for the configuration with router replay as well. It
  credits its LM-head promotion to two earlier recipes and proposes the rest
  of its operation set itself; neither earlier recipe, nor the FP16
  alternative it cites, is in the record. Not assessed beyond that.
title: 'In RL with a separate rollout engine, run the same small set of operations in FP32 in the engine and the trainer, and check their agreement with an engine-against-trainer probability plot'
version: 1
tags:
- numerics-and-precision
- adaptation-and-tuning
- model-stability
- systems-optimization
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B) states the operation set, plots engine against trainer
# probabilities in BF16 and with the set promoted (Figure 6), and reports
# that without it training was unstable. Its quantified agreement is for
# the configuration that adds router replay.
- LIT-867
introduced_by:
# The FP32 LM head comes from earlier recipes the paper cites (Khatri et
# al. 2025, Chen et al. 2025), not in the record. The instruction filed
# here, a matched set of promoted operations checked with a probability
# plot, is stated by LIT-867.
- LIT-867
implementations: []
summary: >-
  An RL run whose rollouts come from an inference engine computes its
  gradient against the trainer's recomputed probabilities, so any numerical
  disagreement between the two is noise in the policy gradient. ZAYA1-8B
  ([LIT-867](../literature.d/LIT-867.md)) keeps BF16 everywhere and promotes the same short list of
  operations to FP32 in both: the LM head and cross-entropy, normalization,
  the router softmax and the residual additions. Its plot of engine against
  trainer probabilities narrows visibly, and with router replay added
  agrees to KL 1.3 × 10⁻⁴. The claim that training was unstable without it
  has no number, and it is one run.
---
<!-- pattern-ok-file: retired-citations SOTA-590 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-519: In RL with a separate rollout engine, run the same small set of operations in FP32 in the engine and the trainer, and check their agreement with an engine-against-trainer probability plot

## What to do

Keep weights and activations in BF16 in both the rollout engine and the
trainer, and promote the **same** short list of operations to FP32 in
**both**. ZAYA1-8B's list ([LIT-867](../literature.d/LIT-867.md), §IV-D):

- the LM-head matmul and the fused cross-entropy accumulation;
- RMSNorm, QK-norm and the attention block's cache state (in its case the
  CCA cache and QK-mean);
- the router softmax, for an MoE;
- the residual-stream additions.

Then check agreement directly: on a batch of rollouts, plot each token's
probability under the engine against its probability under the trainer's
prefill, and report the KL and the correlation. Add operations until the
scatter sits on the identity line. [LIT-867](../literature.d/LIT-867.md) built its list that way,
"incrementally to close engine-trainer log-prob mismatch observed in early
training runs".

On a mixture-of-experts model, do this together with router replay
([SOTA-590](SOTA-590.md)): precision matching narrows the numerical noise, and replay
removes the routing flips that noise would otherwise cause.

## Why

The policy gradient of an RL run with a separate rollout engine is
computed against the trainer's probabilities for tokens the engine
sampled. Where the two disagree, the gradient is taken against a slightly
different policy from the one that generated the data, which adds noise
to the estimate. [LIT-867](../literature.d/LIT-867.md) (§VII-C) frames it as a signal-to-noise problem
rather than a correctness one: with the rest of the recipe stable, the
noise shows up as slower learning, instability at high learning rates, or
plateaus, not as immediate collapse.

**What ZAYA1-8B measured.** [LIT-867](../literature.d/LIT-867.md)'s Figure 6 plots per-token
probabilities from vLLM against the trainer's prefill on one evaluation
batch of 128 prompts × 16 rollouts with 4K-token completions. Read from
the figure (approximate): under uniform BF16 the trainer's probability for
a token the engine gave about 0.5 ranges over roughly 0.2 to 0.8, and many
tokens sit far off the identity line; with the FP32 set the band narrows
to a fraction of that; with router replay added it narrows again. Only the
last panel is quantified: KL 1.3 × 10⁻⁴, Pearson r > 0.9996. The training
claim is stated without numbers: without the FP32 set "agreement degrades
substantially and downstream training is unstable" (§IV-D), with
gradient-norm spikes and stale-policy artifacts under PipelineRL.

**Why not FP16 throughout.** [LIT-867](../literature.d/LIT-867.md) cites a proposal to remove the
mismatch by running both engines uniformly in FP16 (Qi et al. 2025, not in
the record), and says that "in our comparisons" the hardened BF16 path
reached the agreement it needed while keeping BF16's dynamic range. The
comparison is not shown.

## Conditions

- **One model, one run, a figure.** ZAYA1-8B, 0.76B active, PipelineRL at
  two updates of staleness, AMD MI300X. No arm without the FP32 set is
  trained and reported; the evidence that it matters for training is a
  sentence.
- **The quantified agreement includes router replay.** The figure's one
  number is for FP32 plus replay, so it does not say what the FP32 set
  achieves on a dense model or alone.
- **The list is the model's, not a standard.** Its attention entries are
  specific to CCA. The method transfers (promote in both, measure, add until
  the plot is tight); the list may not.
- **The check is on a 4K-token evaluation batch.** Agreement on rollouts of
  the production length (up to 81,920 tokens) is not reported.
- **Staleness is a separate mismatch.** Matching precision makes the
  trainer reproduce the engine's probabilities for the same weights. It
  does nothing about rollouts sampled from weights two updates old, which
  the trust region has to handle.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §IV-D, §VII-C, Figure 6.

## Known implementations

- ZAYA1-8B's RL stack, on vLLM ([LIT-867](../literature.d/LIT-867.md)).
