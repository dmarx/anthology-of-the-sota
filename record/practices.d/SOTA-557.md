---
number: 557
status: Proposed
formerly:
- SOTA-tmpifitm
promote_when: >-
  A comparison of the same n-gram table with and without the hidden-state
  gate, at one placement and one table size, on a backbone without mHC's
  parallel residual branches, scored on downstream benchmarks as well as
  loss, with more than one seed per arm, by a group other than DeepSeek.
  What would not count: another model that ships the gate without
  removing it, and a comparison of Engram against a gateless design read
  at a different depth (OverEncoding at the input), which changes the gate
  and the placement at once.
consensus: unreplicated
consensus_note: >-
  One ablation by one group (LIT-869, §6.2), in validation loss, single
  runs, on a 3B mHC MoE. The Qwen report (LIT-152) reads its table through
  the same gate, citing Engram, without ablating it; that is adoption, not
  a second measurement (DP-005). The only gateless n-gram table in the
  record that was run against Engram, OverEncoding (LIT-872), differs in
  placement and in every other component as well.
title: 'Gate an n-gram memory read with the hidden state it is added to'
version: 1
tags:
- model-architecture
- representation-and-encoding
date: '2026-12-10'
source:
# LIT-869 (Engram) holds the only ablation of the gate: §6.2, Figure 5,
# removing it from a fixed 1.6B table on a 3B MoE.
- LIT-869
introduced_by:
# Engram introduced the context-aware gate for n-gram memory (§2.3),
# "inspired by Attention"; OverEncoding before it summed lookups ungated.
- LIT-869
extends:
# SOTA-326 says to add one early n-gram table; this says how to read it.
- SOTA-326
implementations: []
summary: >-
  Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md) — Engram. Project the retrieved n-gram
  embedding to a key and a value, and scale the value by the sigmoid of the
  dot product of the normalized hidden state and the normalized key before
  adding it to the residual stream. On a 3B MoE with a 1.6B table, removing
  the gate cost about 0.005 of validation loss, against the table's 0.040
  gain over no table (read from Figure 5, single runs, loss only). On an mHC
  backbone each residual branch gets its own gate, and removing that cost
  slightly more.
---
<!-- pattern-ok-file: retired-citations SOTA-326, SOTA-512 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-557: Gate an n-gram memory read with the hidden state it is added to

## What to do

When you add a hashed n-gram embedding table to a language model inside
the network, as [SOTA-326](SOTA-326.md) recommends, do not add the retrieved vector to the
residual stream as it is. Engram's design ([LIT-869](../literature.d/LIT-869.md), §2.3):

1. Concatenate the retrieved n-gram embeddings into one memory vector
   `e_t`, and project it to a key `k_t` and a value `v_t`.
2. Compute a scalar gate `α_t = σ(RMSNorm(h_t)ᵀ RMSNorm(k_t) / √d)` from
   the hidden state `h_t` at the layer where the table is read.
3. Add `α_t · v_t` to the stream (Engram passes it through a short causal
   convolution first; removing that mattered little, below).

On a backbone with several parallel residual branches (mHC), give each
branch its own key projection and its own gate over the shared value.

The table is keyed only on token ids, so the same n-gram retrieves the same
vector whatever it means in this context. The gate is the one place the
context gets a say: the paper's account (§2.3) is that when the memory
contradicts the context, `α_t` goes toward zero. Its case study (§6.5,
Figure 7) shows the gate high on multi-token entities and set phrases. That
is an illustration, not a test.

## Why

**Removing the gate cost about an eighth of the table's gain.** [LIT-869](../literature.d/LIT-869.md)'s
§6.2 ablates a 12-layer 3B MoE (0.56B active, 100B tokens) carrying a fixed
1.6B-parameter table split over layers 2 and 6. The reference reaches
validation loss 1.768 against 1.808 with no table. Figure 5 marks each
ablation, and the text gives no numbers for them. Read from the plot, and
approximate: without the context gate about 1.773, without per-branch
gating (one gate applied after mHC's pre-mapping) about 1.775, without the
convolution about 1.769, and with 4-grams added at the same budget about
1.770. The paper names the per-branch gating, the context gate and the
tokenizer compression (filed as [SOTA-512](SOTA-512.md)) as the three components whose
removal causes "the largest regressions". Every arm is one run.

**The gateless comparison in the record does not isolate it.** Engram's
§3.2 attached its table and OverEncoding's ([LIT-872](../literature.d/LIT-872.md)) to the same fixed 3B
MoE and found Engram gained more from the same memory. OverEncoding has no
gate, but it is also read at the input rather than at layer 2, has no
convolution and averages its lookups with the token embedding. So that
result cannot be credited to the gate, and the record has no other.

**Adoption is not a second measurement.** The Qwen report ([LIT-152](../literature.d/LIT-152.md), §2.3)
injects its n-gram table "through contextual gating mechanism (Cheng et al.,
2026)" and ablates placement and size, not the gate.

## Conditions

- **Loss only, one scale, single runs.** The gate's effect, about 0.005,
  is measured once, on one backbone, in validation loss. No downstream
  score is reported for any component ablation.
- **On mHC.** Every Engram experiment uses a four-branch mHC backbone. The
  per-branch half of this instruction cannot exist without one, and how
  much of the single gate's value depends on it is unmeasured.
- **The gate wants a contextualized hidden state.** The paper explains why
  a single table did better at layer 2 than at layer 1 (about 1.770 against
  1.773, Figure 5): layer 1's hidden state has had no attention yet, so it
  gates poorly. That is the paper's reading of a single-run difference, not
  a measurement of the gate.
- **What replaces the gate in the ablation is not stated.** "w/o gating"
  presumably adds the value with `α_t = 1`. The paper does not say.

## Source

Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md) — §2.3, §2.4, §6.2 (Figure 5), §6.5.

## Known implementations

- Engram (github.com/deepseek-ai/Engram)
- Qwen3.8-Flash-Next's n-gram embedding layer ([LIT-152](../literature.d/LIT-152.md))
