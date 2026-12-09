---
status: Proposed
promote_when: >-
  A group other than DeepSeek trades routed experts for n-gram table
  parameters at a fixed total and fixed active count, at 100 or more tokens
  per active parameter, and reports downstream benchmarks with seed
  variance. The gain must exceed the seed spread on a majority of
  benchmarks, and it must hold on a backbone without mHC. A loss optimum
  alone does not count: both groups already agree on that. Demotes if the
  replication reproduces the Qwen null instead.
title: "Fund n-gram memory from the expert budget: move about a fifth to a quarter of an MoE's inactive parameters into the table"
version: 1
tags:
- model-architecture
- systems-optimization
date: '2026-12-09'
source:
- LIT-tmpco7id
introduced_by:
- LIT-tmpco7id
contested_by:
- LIT-152
consensus: contested
consensus_note: >-
  Two groups ran this trade and agree on the loss optimum, about 25% of the
  inactive parameters in the table. They disagree on whether it moves
  downstream benchmarks. DeepSeek (LIT-tmpco7id) reports gains on all 27
  benchmarks at 27B. Qwen (LIT-152) reports "no clear improvement over the
  MoE-only baseline" and recommends adding the table on top instead
  (SOTA-326). Both are single runs, at different training lengths and on
  different backbones.
implementations: []
summary: >-
  Cheng, Tian et al. (2026), [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md). At 26.7B total and 3.8B active
  parameters, cutting routed experts from 72 to 55 and putting the freed
  5.7B parameters in an n-gram table beats the pure-MoE model on all 27
  benchmarks (MMLU +3.0, BBH +5.0, HumanEval +3.0), single runs at 262B
  tokens. Loss is lowest with 20–25% of the inactive parameters in the
  table, at two compute budgets. Qwen ran the same trade, matched the loss
  optimum and saw no downstream gain.
explained_by:
- THEORY-tmpyj4as
---

<!-- inactive-ok-file: SOTA-326 — Proposed, named as the practice this one contests and is contested by -->

# SOTA-tmpeitjy: Fund n-gram memory from the expert budget: move about a fifth to a quarter of an MoE's inactive parameters into the table

## Source

Cheng, Tian et al. (2026), [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md) — §3.1 (Figure 3, left), §4
(Table 1), Appendix A (Table 5).

## The practice

When an MoE gets an n-gram embedding table, hold the total parameter count
fixed and pay for the table with routed experts. Put about 20–25% of the
inactive parameters, the experts no token selects, into the table. Active
parameters and per-token FLOPs stay the same.

The instruction and its evidence both come from [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md), the paper
that introduced Engram. Its allocation sweep held total and active
parameters fixed and varied only the number of routed experts against the
number of table slots. Validation loss was U-shaped at both compute
budgets tried, 2×10²⁰ and 6×10²⁰ FLOPs, with the minimum near ρ = 75–80%
of the sparse budget left in experts. A model with only 40% of the
sparse budget in experts still matched pure MoE.

The 27B comparison is what makes this a practice rather than a loss
curve. [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md) trained two models with the same backbone, data, order
and 3.8B active parameters. Engram-27B cut routed experts from 72 to 55 and
put 5.7B parameters in tables at layers 2 and 15 (ρ = 74.3%). It scored
higher on all 27 benchmarks: knowledge (MMLU +3.0, CMMLU +4.0), reasoning
(BBH +5.0, ARC-Challenge +3.7), reading (DROP +3.3) and code and math
(HumanEval +3.0, MATH +2.4). The gains outside knowledge tasks are the
paper's surprise, and they are as large as the gains inside.

## Conditions

- **Contested, and the disagreement is downstream.** Qwen ([LIT-152](../literature.d/LIT-152.md), Table
  8) ran this trade at 300 tokens per active parameter on a Gated-DeltaNet
  hybrid. Loss was again lowest at 25% table, 1.197 against 1.202 with no
  table. At that point MMLU fell 0.5, GSM8K 1.1 and MMMLU 2.1, while MATH
  rose 0.5. The report found "no clear improvement over the MoE-only
  baseline" and concluded that tables and experts "play distinct roles".
  That is [SOTA-326](SOTA-326.md)'s opposite instruction. Neither group reports seeds.
  Qwen's 25% is a "parameter ratio" whose denominator the table does not
  state. Engram's is a share of the inactive parameters
- **About 69 tokens per active parameter.** 262B tokens on 3.8B active is
  far shorter training than Qwen's 300. Whether a table buys more in a
  shorter run is untested, and is the first thing a replication should
  vary
- **On mHC.** Every run in [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md) uses a four-branch mHC residual
  stream, and the table is read with a separate gate per branch. That
  gating is among the three components whose removal costs most (§6.2).
  On a single residual stream the trade is unmeasured
- **The optimum is in loss, and it is shallow.** At the larger budget the
  minimum is 0.014 below pure MoE. Downstream at 27B was measured at one
  ratio only
- **Compute-matched means active-matched.** Training time for the lookup,
  the gates and the All-to-All that shards the table is not reported

## What this does not say

**It does not say a bigger table is better.** Above the optimum, loss
rises again as experts are removed. Adding table parameters *on top* of
the budget is a different question, which [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md)'s §3.2 and [SOTA-326](SOTA-326.md)
address.

**It does not settle where the table goes.** Engram-27B reads two tables,
at layers 2 and 15. The placement evidence, that early is better and that
splitting buys almost nothing, is in [SOTA-326](SOTA-326.md).

## Known implementations

- None known outside the paper's own models. Qwen3.8-Flash-Next adds its
  table on top of the expert budget, the opposite choice
- DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) ships 196B of Engram table beside a
  552B backbone, but does not say whether the table was funded from experts,
  and its backbone grew at the same time. It adopts neither allocation, and
  the contest is unchanged
