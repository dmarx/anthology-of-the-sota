---
number: 508
status: Deferred
formerly:
- SOTA-tmp7eciq
promote_when: >-
  A comparison at a fixed accelerator-resident budget of a model with
  per-layer token-keyed tables against the same model without them, and
  against the same table parameters spent as one larger input table or as
  one table read at a single layer, on downstream quality, with the
  on-device latency of fetching the rows measured. What would not satisfy
  it: another release that ships per-layer embeddings, or a whole-model
  comparison with an earlier generation that changed other components at
  the same time, which is all Gemma 4 against Gemma 3n is.
consensus: unassessed
consensus_note: >-
  One lab ships it, in two generations: Gemma 3n (LIT-545) introduced it and
  Gemma 4 (LIT-864) carries it into E2B and E4B. Neither publishes an
  ablation, and Gemma 3n's quality claim is a sentence in a developer guide.
  RWKV-8's DeepEmbed is a related design, cited in LIT-152 and not in the
  record. Adoption, not evidence (DP-005); the field has not been assessed.
title: 'For on-device models, add a token-keyed embedding table for every layer and hold it off the accelerator'
version: 1
tags:
- model-architecture
- inference-optimization
- representation-and-encoding
- systems-optimization
date: '2026-12-10'
source:
# LIT-545 (Gemma 3n) is the design and its only quality claim, asserted.
# LIT-864 (Gemma 4) ships it again with the parameter split in Table 1.
# Neither measures quality against a model without the tables.
- LIT-545
- LIT-864
introduced_by:
- LIT-545
implementations:
- Gemma 3n E2B and E4B
- Gemma 4 E2B and E4B
summary: >-
  Per-Layer Embeddings (Gemma 3n, [LIT-545](../literature.d/LIT-545.md)): each token id looks up a small
  vector for every layer, which that layer gates into its residual stream.
  The rows a sequence needs are known from its token ids, so the table (2.3B
  to 2.8B parameters) can sit in host memory or storage and be prefetched,
  and the accelerator holds only the "effective" 2B or 4B. Gemma 4
  ([LIT-864](../literature.d/LIT-864.md)) ships it again. The memory arithmetic is sound; the quality
  claim has never been measured in public.
---
<!-- pattern-ok-file: retired-citations SOTA-293, SOTA-326 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-508: For on-device models, add a token-keyed embedding table for every layer and hold it off the accelerator

## What to do

When accelerator memory is the binding constraint and host memory or flash
is not, give the model a second embedding table keyed by token id, holding
one small vector per layer, and keep that table off the accelerator:

1. For token `t`, look up a row of the per-layer table and reshape it to one
   vector per layer. Gemma 3n uses 256 dimensions per layer, 35 layers and a
   262,144-token vocabulary, about 2.35B parameters ([LIT-545](../literature.d/LIT-545.md)).
2. Inside each layer, project the hidden state down to that width, apply the
   activation, multiply elementwise by the layer's vector, project back to
   model width, normalize, and add the result to the residual stream.
3. Store the table in host memory or fast storage. Because which rows a
   sequence needs is known from its token ids before any layer runs, fetch
   them ahead of the layers that read them.

## Why

**The placement argument is arithmetic and holds.** Attention and MLP
weights are read for every token; a row of a token-keyed table is read only
for the tokens present. So a table can add parameters without adding to
the accelerator-resident footprint or, beyond a small projection per layer,
to the compute per token. Gemma 3n gives E2B as "over 5 billion parameters"
with "an effective memory load of approximately 1.91 billion", and says only
about 2B (E2B) and 4B (E4B) of "core transformer weights" need to be on the
accelerator ([LIT-545](../literature.d/LIT-545.md)). Gemma 4 ([LIT-864](../literature.d/LIT-864.md), Table 1) lists E2B's embedder as
400M plus 2,340M of per-layer embeddings and E4B's as 670M plus 2,820M, and
calls the two models 2.3B and 4.5B "effective out of 5B and 8B total".

**The quality argument is asserted.** Gemma 3n's developer guide says the
tables "dramatically improve model quality without increasing the
high-speed memory footprint" and gives no number, baseline or ablation
([LIT-545](../literature.d/LIT-545.md)). Gemma 4 adds the parameter split and no comparison. Every
quality figure for E2B and E4B compares a whole model with another whole
model trained differently.

## Conditions

**Deferred, because nothing measures what the tables buy.** In Gemma 3n
they ship together with MatFormer nesting, AltUp, LAuReL and activation
sparsity, and nothing separates their contributions. No published result
compares per-layer tables with the same parameters spent as one larger
input table, as one table read at a single layer, or in the backbone.

**It is for on-device serving.** The case rests on the accelerator being
short of memory and the host not. On a server where weights fit, the
argument is only about parameters per FLOP, which nothing here measures.

**The fetch has to be hidden.** Prefetching works because the keys are
token ids. Whether the transfer is hidden behind compute on a given device
is a property of that device's memory path; neither source reports a
latency with the tables resident against off-loaded.

**It is not an n-gram table.** [SOTA-326](SOTA-326.md) records n-gram embedding memory
read once, early in the network, keyed on several tokens, and says in its
own body that it does not cover this design; [SOTA-326](SOTA-326.md)'s result that a
second n-gram read adds little at a fixed budget does not test a token-keyed
read at every layer.

**Report both parameter counts.** "E2B" is a 5B-parameter model. Headlining
the accelerator-resident count is the reporting choice [SOTA-293](SOTA-293.md) asks to
state beside the other.

## Source

Google DeepMind (2025), [LIT-545](../literature.d/LIT-545.md) — Gemma 3n model overview and developer
guide, the design.
Gemma Team (2026), [LIT-864](../literature.d/LIT-864.md) — Gemma 4, §2 and Table 1.

## Known implementations

- Gemma 3n E2B and E4B
- Gemma 4 E2B and E4B
