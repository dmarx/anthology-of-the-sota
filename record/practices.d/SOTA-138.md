---
number: 138
status: Active
title: 'Train sparse attention natively with a learned top-k indexer, warmed up under dense attention'
version: 3
history:
- version: 2
  date: '2026-09-07'
  note: >-
    Sourced to LIT-143 as well as LIT-142. The Conditions section already
    counted NSA's from-scratch result as evidence — "two production
    generations from one laboratory, plus the from-scratch evidence of
    NSA" — while the field named only the retrofit. The recommendation is
    unchanged.
- version: 3
  date: '2026-12-09'
  note: >-
    Records that DeepSeek-V4.1-Flash (LIT-tmpqqtcd) trained sparse
    attention from scratch with no dense warm-up, without a comparison.
    Title, recommendation and status unchanged; whether the warm-up
    belongs in the title is left open.
tags:
- attention-techniques
date: '2026-09-05'
source:
# LIT-142 introduces the indexer and the warm-up. LIT-143's from-scratch
# result — a natively trained sparse attention matching full attention — is
# the independent evidence the Conditions section already leans on. V4
# (LIT-139) keeps the shape at 1M and is adoption (ADR-017).
- LIT-142
- LIT-143
introduced_by:
- LIT-142
summary: >-
  DeepSeek-AI (2025), [LIT-142](../literature.d/LIT-142.md) — a small FP8 indexer scores past tokens and only the top-k enter attention; initialised for 2.1B tokens with dense attention on and the rest frozen; V4 repeats the pattern with a 1T-token dense warm-up.
---

# SOTA-138: Train sparse attention natively with a learned top-k indexer, warmed up under dense attention

## Source

DeepSeek-AI (2025), [LIT-142](../literature.d/LIT-142.md) — DeepSeek-V3.2.

Make the sparsity a trained part of the model, not a serving-time
approximation. A lightning indexer — few heads, FP8 — scores each query
against every preceding token; only the top-k key-value entries enter the
attention. Before switching it on, warm the indexer up with dense attention
still active and every other parameter frozen (V3.2: 1,000 steps × 16
sequences × 128K tokens, 2.1B tokens), then continue training sparse.
DeepSeek-V4 ([LIT-139](../literature.d/LIT-139.md)) keeps the shape at 1M tokens — compressing the KV
cache along the sequence first, running the indexer over the compressed
entries, and warming up under dense attention for the first 1T tokens
before introducing sparsity at the 64K stage.

Both halves of the recipe come from [LIT-142](../literature.d/LIT-142.md), which introduced DeepSeek
Sparse Attention by retrofitting it onto the DeepSeek-V3.1-Terminus
checkpoint, already extended to 128K, through continued pretraining: the
indexer runs on MLA in its multi-query mode, and only after the 2.1B-token
warm-up is the top-k selector switched on and every parameter trained.

Conditions: two production generations from one laboratory, plus the
from-scratch evidence of NSA ([LIT-143](../literature.d/LIT-143.md)) that a natively trained sparse
attention matches full attention. The warm-up matters because an
uninitialised indexer selects noise; the length of the warm-up scaled from
2.1B tokens for a retrofit to 1T for pretraining. The lab that introduced
the warm-up then dropped it: DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) trained
sparse attention from scratch at 64K "without any dense attention warmup
stages", for 45T tokens "with no instability". No warmed-up comparison is
reported, so this shows a from-scratch run can succeed without the
warm-up, not that the warm-up buys nothing. Evaluated at 64K–1M
contexts; below that the KV cache is not the bottleneck and the indexer is
overhead.

## Sequence

<!-- inactive-ok-block: SOTA-208 — Superseded by this practice, and named here as the first step of the line it supersedes -->

Child et al. ([LIT-225](../literature.d/LIT-225.md), April 2019): the pattern FIXED in the architecture
and chosen by inspecting the data — a local window plus a strided or block-
summary escape, [SOTA-208](SOTA-208.md), which this supersedes. Its enwik8 result, where
the wrong hand-chosen escape lost to dense attention outright, is the argument
for learning the pattern instead → NSA ([LIT-143](../literature.d/LIT-143.md), February 2025): compression, selection and a sliding window,
trained from scratch → DSA (this practice, December 2025): one learned
indexer retrofitted by continued pretraining → CSA and HCA ([LIT-139](../literature.d/LIT-139.md), 2026):
compress, then index, with a heavily compressed dense branch beside it →
CSA2 ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md), 2026): the indexer's keys and cache shared across
groups of layers, some of which rescore them.

## Known implementations

- DeepSeek-V3.2, DeepSeek-V4-Pro, DeepSeek-V4-Flash, DeepSeek-V4.1-Flash
