---
number: 586
status: Proposed
formerly:
- SOTA-tmprgiod
promote_when: >-
  A training-throughput comparison, by any group, of one model with a
  large hashed or n-gram input table trained with the table under plain
  FSDP and with the table row-sharded and read by all-to-all, on the same
  hardware, at two or more table sizes, with the model, the table size and
  the cluster printed for each arm. What would not count: a report that
  uses row sharding and gives its own overhead against a no-table baseline,
  which shows the cost of the table and not the cost of the alternative.
consensus: unreplicated
consensus_note: >-
  One group's statement (LIT-872, §3.3) of a 25% FSDP slowdown, against
  measured overheads of 4.6% and 8.3% for its own sharded design. Engram
  (LIT-869) trains its tables the same way, sharded with an all-to-all,
  and measures nothing about it; that is adoption (DP-005). The technique
  is older than both in part: DLRM (LIT-902) read model-parallel
  embedding tables by all-to-all in 2019, placing whole tables on devices
  rather than splitting one by rows.
title: 'Shard a very large input embedding table by rows across data-parallel ranks and read it by all-to-all, rather than through FSDP'
version: 1
tags:
- distributed-optimization
- systems-optimization
- representation-and-encoding
- recommender-systems
date: '2026-12-10'
source:
# LIT-872 (Over-Tokenized Transformer): §3.3 states the FSDP comparison,
# Table 6 measures the sharded design's overhead against no table.
- LIT-872
# Empty on purpose (ADR-053). LIT-872 does not claim the scheme as new.
# DLRM (LIT-902) was checked: its §3 places whole embedding tables on
# separate devices and reads them by all-to-all, but splits no table by
# rows, so it is the older, narrower form, cited in the body. The paper
# that first split one table by rows was not searched for.
introduced_by: []
implementations: []
summary: >-
  Huang et al. (2025), [LIT-872](../literature.d/LIT-872.md). A hashed n-gram input table of 10⁷ rows is
  billions of parameters, accessed a few rows per token. Under plain FSDP
  its every shard is gathered every step; the paper reports a 25% training
  slowdown and out-of-memory above 5×10⁶ rows. Split by rows across the
  data-parallel ranks and served by all-to-all lookups, the same table cost
  4.6% throughput on OLMoE-1.3B (32 A100s) and 8.3% on OLMoE-7B (64
  A100s). The FSDP figure is a sentence, not a table.
---
<!-- pattern-ok-file: retired-citations LIT-902, SOTA-326 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-586: Shard a very large input embedding table by rows across data-parallel ranks and read it by all-to-all, rather than through FSDP

## What to do

When a model carries an input embedding table far larger than the rest of
the model and reads only a few rows per token (a hashed n-gram table, an
over-sized input vocabulary), take that table out of FSDP's sharding units.
Instead:

1. Split the table by rows, one contiguous block per data-parallel rank.
2. In the forward pass, send each token's row ids to the rank that holds
   them, look the rows up there, and send the vectors back: two
   all-to-alls.
3. In the backward pass, send each row's gradient to its owner with one
   all-to-all, and update it there.

Keep the rest of the model under FSDP, as [SOTA-116](SOTA-116.md) recommends for any model
that will not fit on one device.

## Why

**FSDP moves the whole table to use a sliver of it.** [SOTA-116](SOTA-116.md)'s FSDP
gathers each unit's full parameters before it is used. For a table of
billions of parameters of which a batch touches a few hundred thousand
rows, that is almost all wasted communication and transient memory. A
lookup routed to the owner moves only the rows the batch needs, so its
volume scales with tokens, not with the table.

**One group measured its version.** [LIT-872](../literature.d/LIT-872.md) (§3.3) trains Over-Encoding
tables of up to 12.8M rows (13.1B parameters on OLMoE-1.3B) this way. It
reports that under plain FSDP the table caused "a 25% slowdown" and "easily
runs out of memory" above 5×10⁶ rows, and that with the row sharding a 10⁷
row table reduced throughput by "less than 5%". Its Table 6 measures the
sharded design against the model with no table: OLMoE-1.3B on 32 A100s
went from 1.211 to 1.155M tokens/s (−4.6%), and OLMoE-7B on 64 A100s from
0.494 to 0.453M (−8.3%), which the authors say they had not tuned. The
paper calls the scheme tensor parallelism for the embedding layer; it is
the data-parallel group that holds the shards.

**The all-to-all is older than either paper.** DLRM ([LIT-902](../literature.d/LIT-902.md), §3)
kept a recommendation model's embedding tables out of data parallelism
because replicating tables of many gigabytes on every device was
prohibitive: it placed whole tables on separate devices and exchanged the
looked-up vectors with a personalized all-to-all. It distributes tables,
not the rows of one table, so it is the older and narrower form of this
instruction.

**Engram does the same and measures nothing.** [LIT-869](../literature.d/LIT-869.md) (§2.5) shards its
training tables across GPUs and gathers active rows with an all-to-all,
"enabling the total memory capacity to scale linearly with the number of
accelerators". It reports no training throughput, so it adds no number.

## Conditions

- **The comparison with FSDP is unreported detail.** The 25% has no model
  size, table size, cluster or run behind it in the paper. The measured
  numbers compare the sharded table with no table, not with FSDP.
- **The cost grows with the data-parallel group.** The paper attributes
  its overhead to the all-to-alls, "proportional to the size of data
  parallel", and the 7B run on twice the GPUs paid nearly twice the
  overhead. At much larger groups the balance is unmeasured.
- **The optimizer state goes with the rows.** Each rank updates the rows it
  owns. Neither paper describes how the tables' optimizer (Adam with no
  weight decay, in Engram and Qwen; unstated in [LIT-872](../literature.d/LIT-872.md)) is sharded.
- **For inference, offload instead.** Serving does not need the table on
  the accelerators at all; [SOTA-326](SOTA-326.md) records the host-memory measurements.

## Source

Huang et al. (2025), [LIT-872](../literature.d/LIT-872.md) — §3.3, §4.4, Table 6.

## Known implementations

- Over-Encoding training ([LIT-872](../literature.d/LIT-872.md))
- Engram training ([LIT-869](../literature.d/LIT-869.md), §2.5)
