---
number: 229
status: Proposed
formerly:
- SOTA-tmpe5h20
promote_when: >-
  The curve extended — a second target model, or a second benchmark, or a data
  range wider than the one reported — showing speedup still rising. What would
  not satisfy it: another draft architecture reporting a high speedup, which
  is a claim about that architecture rather than about the returns to data;
  the content here is that the returns do not flatten.
consensus: unreplicated
consensus_note: >-
  One group, one target model, one benchmark, and a data range that is not
  large. The architecture ships in SGLang, which is adoption of the method and
  not a second measurement of the scaling claim.
title: "Scale the draft model's training data, once nothing constrains it to predict the target's features"
version: 1
tags:
- inference-optimization
date: '2026-09-16'
source:
- LIT-185
introduced_by:
- LIT-185
extends:
- SOTA-227
implementations: []
summary: >-
  Draft models had stopped improving with more training data, and [LIT-185](../literature.d/LIT-185.md)
  identifies why: EAGLE trained its draft to regress the target's hidden
  features (with a token loss at a tenth the weight, LIT-tmpxdztf) and read
  tokens off them, which supplies multi-step training signal
  and caps expressiveness. Remove the constraint — predict tokens directly,
  fuse features from several depths, and simulate the multi-step draft during
  training — and the speedup rises with the data instead of flattening. Up to
  6.5x, about 1.4x over the previous version, on roughly 8x the data.
---
<!-- inactive-ok-file: SOTA-tmpb295u, SOTA-tmpdco7u, SOTA-tmpifrk2, SOTA-tmpkjk9x, SOTA-tmpo8yhr, SOTA-tmpqcpjv — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-229: Scale the draft model's training data, once nothing constrains it to predict the target's features

## What to do

If you train your own draft model for speculative decoding ([SOTA-227](SOTA-227.md)), treat
its training data as a lever that keeps paying, and remove the thing that
stops it paying:

- **Predict tokens directly.** Do not train the draft to reproduce the
  target's hidden features and derive tokens from them.
- **Fuse features from several depths** of the target rather than reusing the
  top layer alone, and inject them into every draft layer's keys and values
  rather than mixing them into the input once. With size and data fixed,
  that raised a five-layer autoregressive drafter from τ 4.2 to 4.8 and
  2.1× to 2.4× on GSM8K, and did the same on HumanEval and MT-Bench
  ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 9, one target, single runs). In a block drafter,
  five target layers beat three (Table 7, τ 5.38 → 5.64 on MATH-500).
- **Simulate the multi-step draft during training** — feed the draft's own
  step-one output into step two — which [LIT-185](../literature.d/LIT-185.md) calls *training-time test* and
  which is not optional once the feature loss is gone.

Then scale the data. [LIT-185](../literature.d/LIT-185.md) uses roughly 8x EAGLE's and reports the speedup
still climbing.

## Why

**The ceiling was an objective, not a capacity limit.** Predicting the
target's features is a useful scaffold: it gives the draft a signal for
multi-step generation that pure token prediction does not. It is also a
constraint on what the draft can express, and [LIT-185](../literature.d/LIT-185.md)'s observation is that it
is the binding one — remove it and first-token acceptance improves
immediately with more data.

**Removing it alone breaks the second step**, which is the part worth
understanding rather than copying. Without the feature loss, the draft's
step-one output no longer lands near the ground-truth feature that step two
was trained against, so step-two acceptance collapses. Training-time test
closes that gap by making the training distribution the serving distribution.
The three changes are one change — for a drafter that drafts in steps. A
drafter that fills its block in one pass has no step two: DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) drops training-time test and trains on blocks opened at sampled
anchor positions instead ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)).

**And the reason top-layer features were never enough**: for a full-rank LM
head, the top-layer feature is information-equivalent to the *next* token's
logits. Predicting the *next-next* token from it is hard — heads reading
the top layer alone, as Medusa's do, still reach about 2.2× at batch 1
([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) — and intermediate layers carry more, usable only once the
feature loss is removed.

## What it is worth

Up to **6.5x** speedup, about **1.4x over EAGLE-2** at batch size 1, across
five tasks on both chat and reasoning targets — MT-bench and GSM8K, at
temperature 0.

And, separately: **+40% throughput at batch 64** in SGLang. That number
belongs to [SOTA-227](SOTA-227.md)'s conditions more than to this practice, and it is
recorded there.

## Conditions

**A fixed training set is a second cause of plateau.** A token-predicting
drafter fitted to a fixed dataset flattened and then declined after about
40K steps, while the same drafter trained on text generated by the models
kept improving ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md), T5 drafters, task-specialised targets). The
attribution of EAGLE's ceiling to its feature objective holds only where
the data source is held fixed.

**You have to be training the draft.** Everything here is about how a draft is
built. If you are using someone else's, [SOTA-227](SOTA-227.md) is the practice and this one
is why theirs improved.

**The draft needs the target's intermediate layers.** That rules it out for a
target served behind an API, and couples the draft to a specific target — with
nothing published about what acceptance does when that target is updated.

**"Scaling law" is the paper's word for a trend.** One target, one benchmark,
a data range that is not large, and no fitted exponent or range of validity.
The claim this practice makes is that returns had flattened and no longer do —
not that a particular curve holds.

**The two architectural changes are not ablated apart.** Direct token
prediction and multi-layer fusion are motivated together and measured
together, so their separate contributions are not recoverable from this paper.

**The settings are algorithm-local and stay in the reading.** Layer choices,
fusion details and data volumes belong to [NOTE-163](../notes.d/NOTE-163.md) under [ADR-041](../decisions.d/ADR-041.md).

Training a separate drafter on generated text is [SOTA-tmpifrk2](SOTA-tmpifrk2.md). Medusa's own instruction, heads on the frozen target, is [SOTA-tmpdco7u](SOTA-tmpdco7u.md), superseded by this one. EAGLE's feature-regression objective, the one removed here, is filed as [SOTA-tmpb295u](SOTA-tmpb295u.md) and superseded by this practice. Two parts of EAGLE's drafter that this practice keeps without saying so are filed on their own: the sampled-token input, ablated once at 1.9× → 2.8× ([SOTA-tmpqcpjv](SOTA-tmpqcpjv.md)), and the shared frozen embedding and output head, never ablated ([SOTA-tmpkjk9x](SOTA-tmpkjk9x.md)).

## Known implementations

- SGLang ships the method. That is adoption of the architecture, not an
  independent measurement of the scaling claim, and is counted in
  `consensus_note` per [DP-005](../../docs/design-principles.md#dp-5).
