---
number: 590
status: Proposed
formerly:
- SOTA-tmps4ydg
promote_when: >-
  A run of RL on a mixture-of-experts model, with rollouts from a separate
  inference engine, that trains the same recipe with and without router
  replay at the same learning rates and reports the training curves and the
  final accuracy of each arm, with more than one seed per arm or a
  divergence that recurs across seeds. What would not satisfy it: another
  engine-against-trainer probability plot, which shows that replay removes
  a mismatch and not what the mismatch costs; or another model report that
  ships router replay and calls it essential.
consensus: unreplicated
consensus_note: >-
  The record holds one report of router replay, ZAYA1-8B (LIT-867), which
  adopts it from Ma et al. (LIT-941) and
  measures it in one figure and one qualitative sentence. The originating
  paper is registered from its abstract and has not been read, so the record cannot yet say
  whether a second group's result agrees. Use in a lab's recipe is adoption,
  not evidence (DP-005).
title: "In RL on a mixture-of-experts model whose rollouts come from a separate inference engine, replay the engine's expert choices in the trainer"
version: 1
tags:
- adaptation-and-tuning
- model-stability
- model-architecture
- systems-optimization
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B) is the only evidence in the record: Figure 6's
# engine-against-trainer probability plots with and without replay, the
# final one quantified, and the report that learning rates which diverged
# without replay became usable with it. The method is Ma et al.
# (LIT-941), registered from its abstract and unread, so it is
# introduced_by and not evidence.
- LIT-867
introduced_by:
- LIT-941
implementations: []
summary: >-
  When an MoE's rollouts are sampled by one engine and its gradient is
  computed by another, small numerical differences can send a token to a
  different expert in each, so the trainer differentiates a computation the
  rollout never ran. Router replay records the engine's per-token, per-layer
  expert indices and forces the trainer to use them. ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md))
  credits it as its most important MoE-specific stability fix and shows it
  tightening engine–trainer agreement to KL 1.3 × 10⁻⁴; the stability claim
  itself has no number, and it is one run.
---
<!-- pattern-ok-file: retired-citations LIT-941, SOTA-146, SOTA-519 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-590: In RL on a mixture-of-experts model whose rollouts come from a separate inference engine, replay the engine's expert choices in the trainer

## What to do

When the rollouts of an RL run on a mixture-of-experts model come from an
inference engine (vLLM, SGLang) and the gradient is computed by a separate
training stack:

1. Have the engine record, for every generated token and every MoE layer,
   the indices of the experts it routed to.
2. Ship those indices with the rest of the rollout batch (token IDs,
   masks).
3. In every trainer forward pass over the rollout, use the recorded indices
   in place of the trainer's own top-k over the router scores.

ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md), §IV-C) writes the indices to a shared-memory buffer
during decode, overlapped with decoding so it does not slow generation, and
packs them with the batch, so replay costs no separate transport step. The
report does not say how the trainer computes the gating weight of the
replayed expert.

Do it together with matching the precision of the logit path in both
engines ([SOTA-519](SOTA-519.md)). Replay removes the routing discontinuity and
nothing else; the remaining mismatch is numerical.

## Why

**A routing flip is a discontinuity, not a small error.** In a dense model
a small numerical difference between engine and trainer moves a logit a
little. In an MoE the same difference can push a token across a router
decision boundary, so the trainer computes that token through a different
expert from the one that generated it, and the gradient for that token is
taken against a computation the rollout never ran. [LIT-867](../literature.d/LIT-867.md) argues this is
worst at top-1, where the whole feed-forward output changes with the flip,
and in long rollouts, where flips accumulate along the sequence (§VII-C).
The argument is the paper's; it is not measured by counting flips.

**What ZAYA1-8B measured.** [LIT-867](../literature.d/LIT-867.md)'s Figure 6 plots per-token
probabilities from vLLM against the trainer's prefill on one evaluation
batch of 128 prompts × 16 rollouts with 4K-token completions, under three
configurations: uniform BF16, BF16 with a set of operations promoted to
FP32 in both engines, and that plus router replay. Only the last is
quantified: KL 1.3 × 10⁻⁴ and Pearson r > 0.9996. Read from the figure
(approximate), the band of trainer probabilities around the identity line
narrows visibly at each step, and the replay panel is the tightest; no
number is given for the first two panels, so how much of the final
agreement is replay's is not stated. The training-side claim is one
sentence: "high learning rates that were unstable without replay became
usable with replay" (§VII-C), with no curve, learning rate or count of
diverged runs. The authors call replay "the single most important
MoE-specific change for RL stability" (§IV-C).

## Conditions

- **One model, one run.** ZAYA1-8B is a 0.76B-active, 8.4B-total MoE with
  16 experts and top-1 routing, trained with PipelineRL at a staleness of
  two updates. No arm without replay is reported, and no other MoE.
- **Top-1 is where the argument is strongest.** At top-k with k > 1, a flip
  of the k-th expert moves only that expert's weighted share of the
  output. No paper in the record measures how much replay matters as k
  grows; [NOTE-438](../notes.d/NOTE-438.md) leaves it as an open question.
- **It is not the only answer to MoE instability in RL.** GSPO ([LIT-180](../literature.d/LIT-180.md),
  in [SOTA-146](SOTA-146.md)) moves the importance ratio to the sequence level for the
  same reason, and keeps routing free. The two have not been compared.
- **Replay fixes the trainer to the engine's routing; it does not make the
  routing correct.** If the engine's routing is itself the problem (a
  quantized router, a different kernel), replay trains the policy on it.
- **The method is Ma et al.'s.** [LIT-941](../literature.d/LIT-941.md) first stated it as Rollout
  Routing Replay: record the inference engine's routing and replay it in
  training, which its abstract says reduces the training–inference KL,
  prevents collapse of RL training and beats GSPO and TIS. It is
  registered from that abstract and not read here. Its own evidence may
  be stronger than ZAYA1-8B's and should be read before this practice's
  status is reconsidered.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §IV-C, §VII-C, Figure 6.

## Known implementations

- ZAYA1-8B's RL stack, on vLLM ([LIT-867](../literature.d/LIT-867.md)).
