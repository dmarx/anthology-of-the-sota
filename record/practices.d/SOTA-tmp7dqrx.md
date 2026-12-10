---
status: Deferred
promote_when: >-
  A comparison of the same drafter, at the same size and on the same
  training data, with and without access to the target's cached keys and
  values, reporting acceptance, drafting cost and end-to-end tokens per
  second against plain decoding in one serving engine, at the prompt
  lengths where a drafter's own prefill would cost something. What would
  not satisfy it: another model report shipping such a drafter, which is
  adoption (DP-005); or a drafter of this kind reporting a speedup over
  plain decoding or over a different drafter, which is a claim about that
  drafter and not about where it reads the context from.
consensus: unassessed
consensus_note: >-
  One lab ships it (Gemma 4, LIT-864) and reports no acceptance rate,
  draft length or speedup for it. GliDe (LIT-tmpji3pi) gave a draft model
  cross-attention to the target's cached keys and values beside its own
  self-attention cache, and reports walltime speedups on Vicuna. It is
  skimmed (§1 and §3, NOTE-tmpxjdkj) and its experiments are not read:
  its text mentions a controlled experiment on the KV cache that may be
  what `promote_when` asks for, and that is the first thing a full
  reading should check. Not judged against the field until it is.
title: "Let the drafter cross-attend to the target's KV cache instead of prefilling a cache of its own"
version: 1
tags:
- inference-optimization
- model-architecture
- attention-techniques
date: '2026-12-10'
source:
# LIT-864 (Gemma 4) is the statement and the only shipped instance in the
# record; it measures nothing about the drafter. LIT-tmpeien5 (DFlash)
# Table 9 is the nearest evidence on the conditioning half: with size and
# data fixed, giving every draft layer keys and values built from the
# target's context beat feeding the target's features in once at the input.
- LIT-864
- LIT-tmpeien5
# Searched: GliDe (LIT-tmpji3pi, 2024) is the earliest drafter known here
# that reads the target's cached keys and values, but its §3 keeps the
# drafter's own self-attention cache and adds the cross-attention beside
# it, so it does not state "instead of prefilling a cache of its own". No
# earlier statement of that was found; nothing was searched beyond GliDe.
# LIT-864 is left out because a near design two years older makes it an
# unsafe origin to assert (ADR-053).
introduced_by: []
extends:
- SOTA-227
implementations: []
summary: >-
  Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md). Gemma 4's drafters are four-layer
  Transformers that take the target's last-layer activation and the next
  token's embedding, and cross-attend to the keys and values the target
  has already cached, so the drafter never prefills the prompt through
  layers of its own and can draft to any length. The report credits the
  design with removing the drafter's prefill and gives no acceptance rate,
  draft length or speedup anywhere. Deferred: a shipped design with no
  measurement.
---
<!-- inactive-ok-file: LIT-tmpji3pi, NOTE-tmpxjdkj, SOTA-229 — Deferred/Proposed/Skimmed; cited as related work, its status noted where it bears -->

# SOTA-tmp7dqrx: Let the drafter cross-attend to the target's KV cache instead of prefilling a cache of its own

## What to do

When you build a separate drafter for [SOTA-227](SOTA-227.md)'s accept-reject decoding
and you serve it beside the target in the same engine:

1. Feed the drafter the target's last hidden state together with the
   embedding of the token at the next position, as EAGLE-style drafters
   do.
2. Instead of giving the drafter self-attention over a cache of its own,
   let its layers **cross-attend to the keys and values the target already
   holds** for the context. Gemma 4 draws them from the target's last
   local and last global layers ([LIT-864](../literature.d/LIT-864.md), Figure 1).
3. Keep only the draft tokens of the current cycle on the drafter's side.
   The prompt is never run through the drafter, and nothing on the
   drafter's side grows with the context.

## Why

**It removes a cost that [SOTA-227](SOTA-227.md)'s formula does not show.** [SOTA-227](SOTA-227.md)
charges the drafter `c` per drafted token. A drafter with its own cache
also has to prefill the whole prompt through its layers before it can draft
at all, and keep that cache in memory beside the target's. Gemma 4 states
the purpose in exactly those terms: the drafter "cross-attends to the KVs
of the main model ... thus eliminating the need for MTP prefill and
supporting any draft length" ([LIT-864](../literature.d/LIT-864.md), §2.6). The drafter is four layers,
three local and one global, at width 256 for E2B and E4B and 1,024 for the
26B and 31B models. That is the whole of the paper's case. It reports no
acceptance rate, draft length or speedup for any model, and nothing in the
report compares the drafter with a version that keeps its own cache.

**Reading the target's context at every layer is the better conditioning,
in the one comparison that holds the rest fixed.** DFlash ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md),
Table 9) trains four five-layer drafters for Qwen3-4B on the same data and
finds that building keys and values from the target's features in every
draft layer beats feeding those features in once at the input, under both
autoregressive and block drafting (τ +0.3 to +0.7 on three tasks, one
target, single runs). DFlash projects hidden states from five target layers
into its own keys and values; Gemma 4 reuses the target's cached keys and
values as they are. They are neighbours, not the same design, and nobody in
the record has compared the two.

## Conditions

**Deferred, and why.** This is a shipped design with a stated rationale
and no measurement. The rationale is arithmetic about the drafter's
prefill and is sound as far as it goes, but whether the drafter that reads
the target's cache accepts as many tokens as one with its own context, and
what the cross-attention costs per drafted token, is unmeasured. The
nearest earlier design known here, GliDe ([LIT-tmpji3pi](../literature.d/LIT-tmpji3pi.md)), gives a small
drafter cross-attention to the target's cached keys and values but keeps the
drafter's own self-attention cache over the sequence, and reports walltime
speedups on Vicuna for that. It reads the target's cache in addition to its
own, not instead of it, so its numbers bear on the conditioning and not on
the removed prefill. Read it before promoting or retiring this.

**It ties the drafter to the target's cache layout.** The drafter must be
trained against the target's own keys and values at the layers it reads,
so it is specific to one target checkpoint, as every feature-reading drafter
is ([SOTA-229](SOTA-229.md)'s conditions). A change to the target's cache (quantizing it,
sharing it across layers, evicting from it) changes the drafter's input.
Gemma 4 ships both: an int8 KV cache in its quantized releases and
cross-layer KV sharing in E2B and E4B ([LIT-864](../literature.d/LIT-864.md), Table 3 and §2). The report
does not say how the drafter interacts with either.

**It needs the drafter inside the serving engine.** A drafter served
separately, or a target behind an API, cannot read the cache.

**The name misleads.** Gemma 4 calls this a "multi-token prediction"
drafter. It is an autoregressive draft model, not the auxiliary prediction
heads of [SOTA-162](SOTA-162.md), and the report does not say whether it is trained with
the backbone or after it ([NOTE-427](../notes.d/NOTE-427.md)).

## Source

Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4, the design.
Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, per-layer conditioning on the
target's context against input-only conditioning.

## Known implementations

- Gemma 4 (all five models ship a drafter of this kind). Adoption, not
  evidence ([DP-005](../../docs/design-principles.md#dp-5)).
