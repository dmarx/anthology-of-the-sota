---
number: 512
status: Proposed
formerly:
- SOTA-tmp8bk59
promote_when: >-
  A comparison of the same n-gram table with and without the id
  normalization, at equal table parameters, on a backbone other than
  Engram's mHC MoE, scored on downstream benchmarks as well as loss, with
  more than one seed per arm and the numbers printed. Demotes if such a
  comparison reproduces the Qwen null. What would not count: another loss
  ablation on one run, or a statement, either way, without numbers.
consensus: contested
consensus_note: >-
  Two groups, opposite verdicts, neither with numbers a reader can check.
  DeepSeek (LIT-869) found removing the normalization among the three
  largest regressions in validation loss on a 3B MoE, single runs, read
  from a plot. Qwen (LIT-152) tried "token normalization for vocabulary
  compression (Cheng et al., 2026)" and "observed no consistent performance
  gains", with no table and no statement of what was measured. The runs
  differ in backbone, tokenizer and training length (300 tokens per active
  parameter at Qwen).
title: 'Before forming n-gram memory keys, collapse token ids that normalize to the same text'
version: 1
tags:
- representation-and-encoding
- model-architecture
date: '2026-12-10'
source:
# LIT-869 (Engram) holds the only measurement: §6.2, Figure 5, removing
# the compression from a fixed 1.6B table on a 3B MoE.
- LIT-869
introduced_by:
# Engram's "tokenizer compression" (§2.2), a precomputed surjection on
# token ids by NFKC and lowercasing.
- LIT-869
contested_by:
# Tried the same normalization and saw "no consistent performance gains".
- LIT-152
extends:
# SOTA-326 says to add one early n-gram table; this says how to key it.
- SOTA-326
implementations: []
summary: >-
  Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md) — Engram's tokenizer compression.
  Precompute a map from each token id to a canonical id by normalized text
  (NFKC, lowercasing), so that "Apple" and " apple" form the same n-gram
  key. It shrinks a 128k vocabulary by 23%. Removing it from a 1.6B table on
  a 3B MoE cost about 0.006 of validation loss against the table's 0.040
  gain (Figure 5, single runs). The Qwen report tried it and found no
  consistent gain.
---
<!-- pattern-ok-file: retired-citations SOTA-326, SOTA-557 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-512: Before forming n-gram memory keys, collapse token ids that normalize to the same text

## What to do

When you key a hashed n-gram embedding table on the last two or three
tokens, as [SOTA-326](SOTA-326.md) recommends, key it on canonical ids rather than raw ones.
Precompute once a surjective map from the tokenizer's ids to canonical ids,
merging every pair of tokens whose text is equal after NFKC normalization
and lowercasing, and form each n-gram from the mapped ids. The model's own
token embedding and output head keep the raw ids; only the memory's keys
change. Engram's map merged 23.43% of a 128k vocabulary ([LIT-869](../literature.d/LIT-869.md), §2.2 and
Appendix C, Table 6).

The reason given is collisions of meaning rather than of hashes: a subword
tokenizer gives disjoint ids to forms a reader treats as one word, so the
table spends separate rows, and separate training signal, on each.

## Why

**Engram's ablation puts it among the three components that matter most.**
[LIT-869](../literature.d/LIT-869.md)'s §6.2 removes each component from a 12-layer 3B MoE (0.56B active,
100B tokens) carrying a fixed 1.6B table at layers 2 and 6. The reference
reaches validation loss 1.768, against 1.808 with no table. Without the
compression the plot shows about 1.774 (Figure 5, read off the plot,
approximate): about 0.006, or a seventh of the table's gain. The text ranks
it with per-branch gating and the context gate ([SOTA-557](SOTA-557.md)) as the
removals that cause "the largest regressions". One run per arm, loss only.

**Qwen tried it and found nothing.** The Qwen report ([LIT-152](../literature.d/LIT-152.md), §2.3)
explored "token normalization for vocabulary compression (Cheng et al.,
2026)" among other parameter-efficiency strategies and "observed no
consistent performance gains in our training recipe". It prints no numbers
and does not say whether the measure was loss or benchmarks. Its recipe
differs from Engram's in backbone (a Gated DeltaNet hybrid without mHC),
tokenizer and training length (300 tokens per active parameter, against
about 100B tokens on 0.56B active in Engram's ablation). Neither paper
reports seeds, so the two results are not yet in conflict beyond what noise
could produce, and nothing in either says which difference would decide it.

## Conditions

- **It depends on the tokenizer.** The 23% merge is for DeepSeek-V3's
  128k tokenizer. A tokenizer that already normalizes case, or one with a
  small vocabulary, has less to merge; one that splits words by case and
  leading space has more.
- **Loss only, one scale, single runs**, from the group that designed it.
- **It discards information the table could use.** Case and leading
  whitespace distinguish a sentence start or a proper noun. The token
  embedding still sees the raw id, which is presumably why the loss does
  not suffer; neither paper tests a version without the raw embedding.

## Source

Cheng, Tian et al. (2026), [LIT-869](../literature.d/LIT-869.md) — §2.2, §6.2 (Figure 5), Appendix C.
Contested by Qiu et al. (2026), [LIT-152](../literature.d/LIT-152.md) — §2.3.

## Known implementations

- Engram (github.com/deepseek-ai/Engram)
