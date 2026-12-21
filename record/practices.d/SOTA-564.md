---
number: 564
status: Deferred
formerly:
- SOTA-tmpjplen
promote_when: >-
  A controlled pretraining comparison of the same model with and without
  the tanh caps, and against QK-norm (SOTA-192) at the same scale, that
  reports loss, the attention-logit and output-logit magnitudes over
  training, and whether either arm diverges, at a learning rate high
  enough that the uncapped baseline is at risk. What would not satisfy it:
  another model report that ships the caps, or the same lab's later switch
  away from them, neither of which measures anything.
consensus: unassessed
consensus_note: >-
  Shipped by Gemma 2 (LIT-883) at all three sizes, with no ablation and no
  stated reason; dropped by Gemma 3 (LIT-868) for QK-norm, also without an
  ablation. Neither is evidence (DP-005). The record holds no measurement
  of what the caps do, and has not looked for one outside the Gemma
  reports.
title: 'Bound the attention logits and the final output logits with a tanh soft-cap'
version: 1
tags:
- model-stability
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-883 (Gemma 2) §2 is the only document in the record that states and
# specifies the caps. It contains no run without them.
- LIT-883
introduced_by:
# Gemma 2 cites Bello et al. (LIT-919) for capping logits with tanh.
# Its Appendix A.2 caps one pointer network's output logits, for exploration
# under RL: the older, narrower form, cited in the body. LIT-883 is the
# earliest statement the record holds of capping every attention layer's
# logits and a language model's output logits.
- LIT-883
implementations:
- Gemma 2 (2.6B, 9B, 27B)
summary: >-
  Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md). Replace each attention logit z by c ·
  tanh(z / c) before the softmax, with c = 50, and the final output logits
  likewise with c = 30, so both stay inside ±c while small values pass
  almost unchanged. Gemma 2 trained 2.6B, 9B and 27B models this way, to
  13T tokens at 27B, with no QK-norm, and gives neither a reason nor a run
  without the caps. Gemma 3 replaced the attention cap with QK-norm, also
  unablated. Filed so the record has a place for the evidence when it
  comes.
---
<!-- pattern-ok-file: retired-citations LIT-919, SOTA-158 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-564: Bound the attention logits and the final output logits with a tanh soft-cap

## What to do

As specified by Gemma 2 ([LIT-883](../literature.d/LIT-883.md), §2):

- In every attention layer, replace each logit (the scaled query-key dot
  product, before the softmax) with `soft_cap * tanh(logits / soft_cap)`,
  with `soft_cap = 50`.
- Apply the same function to the final layer's output logits with
  `soft_cap = 30`.

Near zero the function is the identity; far from zero it saturates at
±soft_cap. Unlike a hard clip, its gradient never becomes exactly zero.

## Why it is Deferred

**The record holds no evidence for it, and none against it.** [LIT-883](../literature.d/LIT-883.md)
ships the caps at 2.6B, 9B and 27B, to 2T, 8T and 13T tokens, and says
only how they are computed. It ablates other choices in the same section
(GQA against MHA, depth against width, a narrower sliding window at
inference; Tables 8 to 10) but
not these. Its note ([NOTE-448](../notes.d/NOTE-448.md)) grades the claim that the caps stabilise
training as unsupported.

**The same lab moved away from it, also without evidence.** Gemma 3
([LIT-868](../literature.d/LIT-868.md), §2) says "we replace the soft-capping of Gemma 2 with QK-norm",
citing three papers on QK-norm and running no comparison. That is a
change of mind with no stated reason, not a result. Nothing in the
record shows that QK-norm does the same job better, so this practice is
not Superseded by [SOTA-192](SOTA-192.md).

**What it is for, as far as the record can say.** Unbounded attention
logits are the failure [SOTA-192](SOTA-192.md) (normalize queries and keys) and [SOTA-131](SOTA-131.md)
(rescale query and key weights when logits exceed a threshold) exist to
prevent. A tanh cap enforces the same bound on the logits themselves,
without touching queries, keys or weights. [SOTA-192](SOTA-192.md) records it as the
third route beside those two. The output-logit cap bounds the final
softmax in the same way; the record has no other practice that does.

**The function is older than the practice.** Bello et al. ([LIT-919](../literature.d/LIT-919.md),
Appendix A.2), whom Gemma 2 cites for it, replaced a pointer network's
output logits u with C · tanh(u) to keep its tour distribution from
becoming too sharp during policy-gradient training, and report at C = 10
that it "helps with exploration and yields marginal performance gains"
(§5). That is one cap on one output distribution, for exploration, not a
bound on every attention layer's logits for stability, so it is the older
and narrower form and the practice's origin stays with Gemma 2.

## Conditions

- **Untested in every respect.** No measurement of loss, stability, or
  the logit magnitudes the caps are meant to bound.
- **Cost in attention kernels.** A tanh on the logits sits inside the
  softmax, so a fused attention kernel has to support it as a score
  modification; it cannot be applied outside the kernel the way QK-norm
  is applied to its inputs. [LIT-883](../literature.d/LIT-883.md) does not discuss this.
- **The constants are Gemma 2's.** 50 and 30 are not justified, and how
  they should change with head dimension or vocabulary is not discussed.
- **Neighbours that bound something else.** [SOTA-158](SOTA-158.md) soft-caps
  activations with a scaled tanh for low-precision range; that bounds the
  MLP's activation function, not the attention logits.

## Source

Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md) — Gemma 2: Improving Open Language Models at a
Practical Size, §2. Read as [NOTE-448](../notes.d/NOTE-448.md).

## Known implementations

- Gemma 2 2.6B, 9B and 27B
