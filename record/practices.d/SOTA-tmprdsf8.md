---
status: Proposed
promote_when: >-
  One drafter in one serving engine, verified as a chain and as trees of
  several sizes, measured in tokens per second at several batch sizes or
  concurrencies, with the crossover points stated and more than one run
  per cell, by a group other than DFlash's. What would not satisfy it:
  another drafter reporting that it holds up under load better than a
  tree-based baseline, which compares drafters as well as tree sizes; or
  an engine defaulting to small trees, which is adoption (DP-005).
consensus: unreplicated
consensus_note: >-
  One measurement of tree size under load (DFlash, LIT-tmpeien5, Table 5,
  one target, three tasks, single runs). EAGLE (LIT-tmpxdztf) dropped its
  tree at batch 7 as a choice and said a smaller tree "might be
  preferable" as batch grows, without measuring it. EAGLE-3 (LIT-185)
  reports a throughput gain at batch 64 in SGLang with a tree setting the
  record has not checked, which is not a contradiction but is the reason
  to measure rather than assume.
title: "Shrink the draft tree as batch size or concurrency grows, and measure where a larger tree stops paying in the engine you serve with"
version: 1
tags:
- inference-optimization
- systems-optimization
date: '2026-12-10'
source:
# LIT-tmpeien5 (DFlash) Table 5 is the measurement: one EAGLE-3 drafter
# with 10- and 60-token trees in SGLang from concurrency 1 to 32.
# LIT-tmpxdztf (EAGLE) states the instruction, acts on it at batch 7, and
# measures its speedup falling from batch 1 to 4 (Table 7).
# LIT-tmpjf0g5 (Medusa) Figure 4 shows tokens per second falling with tree
# size already at batch 1, once the verify pass turns compute-bound.
- LIT-tmpeien5
- LIT-tmpxdztf
- LIT-tmpjf0g5
introduced_by:
# EAGLE (2024) is the earliest statement in the record: "as batch size
# increases and redundant computational resources decrease, a smaller tree
# might be preferable" (Appendix A). Earlier statements outside the record
# were not searched for.
- LIT-tmpxdztf
extends:
- SOTA-tmp4ix89
implementations: []
summary: >-
  A draft tree spends the target's idle arithmetic, and load takes the idle
  arithmetic away. In DFlash's serving table ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)), EAGLE-3 with a
  60-token tree on LLaMA-3.1-8B went from 1.8–2.0× at concurrency 1 to
  0.5–0.6× at 32, slower than plain decoding, while the same drafter with a
  10-token tree held 0.9–1.2×; the larger tree was ahead or level at 1 and
  behind from 8 on. EAGLE dropped its tree at batch 7 without measuring the
  alternative. One measurement, single runs: shrink the tree as load grows,
  and find the crossover in your own engine.
---
<!-- inactive-ok-file: SOTA-tmpbhwv4, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmprdsf8: Shrink the draft tree as batch size or concurrency grows, and measure where a larger tree stops paying in the engine you serve with

## What to do

When you verify a tree of drafts ([SOTA-tmp4ix89](SOTA-tmp4ix89.md)) in a server that batches
requests:

1. Treat the number of tokens verified per cycle as a function of load,
   not a constant fixed at batch 1.
2. Measure tokens per second for at least two tree sizes, and plain
   decoding, at the batch sizes or concurrencies you actually serve, in
   the engine you serve with.
3. Use the larger tree only below the load at which it stops winning, and
   fall back to a small tree, or a chain, above it.

## Why

**The tree's gain is paid for with arithmetic that load uses up.**
[SOTA-227](SOTA-227.md)'s argument is that decoding one stream leaves the accelerator's
arithmetic idle, and [SOTA-tmp4ix89](SOTA-tmp4ix89.md)'s tree spends more of it per pass. With
more streams in the batch, each extra verified token displaces real work.
Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Figure 4) already shows the limit at batch 1: as
dense trees grew toward 256 candidates, tokens per second fell while
acceptance per step still rose (logarithmically, in the paper's words),
because the verify pass became compute-bound. Plotted values only.

**One measurement puts the crossover between concurrency 1 and 8.** DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 5) served LLaMA-3.1-8B-Instruct with the official
EAGLE-3 drafter in SGLang on one B200 (Spec-v1, no scheduling overlap),
with 7 draft steps, top-k 10, and either 10 or 60 tokens verified:

| task | tree | c = 1 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|
| GSM8K | 60 | 1.9× | 1.6× | 1.3× | 0.9× | 0.6× |
| GSM8K | 10 | 1.6× | 1.5× | 1.4× | 1.2× | 1.0× |
| HumanEval | 60 | 2.0× | 1.7× | 1.3× | 0.9× | 0.6× |
| HumanEval | 10 | 2.0× | 1.9× | 1.8× | 1.5× | 1.2× |
| Alpaca | 60 | 1.8× | 1.5× | 1.2× | 0.8× | 0.5× |
| Alpaca | 10 | 1.5× | 1.4× | 1.4× | 1.1× | 0.9× |

The 60-token tree is ahead or level at concurrency 1 and behind from 8 on in
all three tasks, and below plain decoding from 16. The 10-token tree stays
at or above 1× to 32 on two of three. Plain decoding's throughput rose from
about 250 to about 5,400 tokens/s over the same range.

**The originating group made the same call without the measurement.**
EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), §4.4) reports its speedup on Vicuna 7B falling from
2.90× at batch 1 to 2.76× at 4, and 3.01× to 2.40× on LLaMA2-Chat 70B
(Table 7), and for its throughput figure at batch 7 it drops the tree:
"Tree attention consumes more computational resources. At bs=7, the
computational resources are less abundant, making the non-use of tree
attention more advantageous." It never runs the tree there.

## Conditions

**Single runs, one target, one engine.** The crossover in DFlash's table
is for one 8B target on one B200 in one SGLang configuration. Where it
falls depends on the target's size, the hardware's ratio of arithmetic to
bandwidth, and the engine's scheduling, which is why the instruction is to
measure it.

**It is not a statement that speculation loses under load.** The 10-token
tree stays above 1× on two of three tasks at concurrency 32, a block
drafter in the same table holds 1.4–1.8× there ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)), and
EAGLE-3 reports a throughput gain at batch 64 in SGLang ([LIT-185](../literature.d/LIT-185.md), recorded
in [SOTA-227](SOTA-227.md)). Which verify budget it used there is not recorded.

**No load-dependent schedule is tested.** Every number here is a fixed
tree at a fixed load. Switching tree size with load, as this instruction
says, is untested anywhere in the record, and so is the choice of tree
shape under load: [SOTA-tmpbhwv4](SOTA-tmpbhwv4.md)'s per-context tree was measured only at
batch 1.

## Source

Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, two tree sizes across
concurrency.
Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, the statement and the batch study.
Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa, speed against tree size at batch 1.

## Known implementations

-
