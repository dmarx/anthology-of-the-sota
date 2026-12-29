---
number: 24
status: 'Superseded'
title: 'Keep key/value projections shared across heads while query projections remain separate'
short_label: "Shared KV across heads"
version: 2
history:
- version: 2
  date: '2026-09-07'
  note: >-
    Superseded by SOTA-109. the shared key/value projections that are multi-query attention had stood Active beside
    "Prefer GQA to MQA or MHA", so the record advised both at once; grouped-
    query attention keeps most of the cache saving without the quality cost.
    Attribution corrected in the same pass: the source is Shazeer (2019),
    not "Dao et al." as the migrated stub said.
superseded_by:
- SOTA-109
tags:
- model-architecture
date: '2026-08-24'
source:
- LIT-024
introduced_by:
- LIT-024
summary: >-
  Shazeer (2019), [LIT-024](../literature.d/LIT-024.md) — [ARXIV-1911.02150](https://arxiv.org/abs/1911.02150).
---

# SOTA-024: Keep key/value projections shared across heads while query projections remain separate

## Source

Shazeer (2019), [LIT-024](../literature.d/LIT-024.md) — [ARXIV-1911.02150](https://arxiv.org/abs/1911.02150).

## What the paper showed

This is the architecture [LIT-024](../literature.d/LIT-024.md) introduced as multi-query attention: project
queries per head as usual, but project one set of keys and values shared by
every head, so the decode-time cache holds a single K and V per layer instead
of one per head. The paper's reason is bandwidth. Incremental decoding is
bound by reloading the keys and values, so shrinking them by the head count is
what buys the speed. The quality cost is stated qualitatively, as "only
minor quality degradation" against the multi-head baseline.

## Superseded

Grouped-query attention ([SOTA-109](SOTA-109.md)) replaced this. GQA gives each
*group* of query heads its own key/value head rather than sharing one across
all of them, which keeps most of multi-query attention's shared key/value projections's cache saving without its quality
cost, and can be uptrained from a multi-head checkpoint.

This stood as `Active` alongside [SOTA-109](SOTA-109.md)'s "prefer GQA to MQA
or MHA", so the record advised both at once. The body stays; only the status
moved.
