---
number: 465
status: Proposed
formerly:
- SOTA-tmp2gvcs
promote_when: >-
  A comparison nobody has run: the same learned-indexer sparse-attention
  model trained from scratch twice, once with a dense-attention warm-up and
  once without, at matched total tokens, reporting loss and long-context
  retrieval at the deployed length (RULER, MRCR or NIAH at 64K and above)
  with run-to-run variance. Promotes if the no-warm-up arm is within that
  variance; demotes if the warm-up arm wins clearly. Another model report
  that trains without the warm-up and says it was stable does not count,
  and neither does a comparison against full attention alone.
title: 'Train sparse attention from scratch without a dense-attention warm-up, and keep the warm-up for retrofitting an indexer onto a trained dense model'
short_label: "Sparse attention at init"
version: 1
tags:
- attention-techniques
- training-optimization
date: '2026-12-09'
source:
- LIT-877
- LIT-143
introduced_by:
- LIT-877
extends:
- SOTA-138
consensus: unreplicated
consensus_note: >-
  Two from-scratch runs without a dense warm-up have been published, from
  two architectures by one laboratory: NSA at 27B and DeepSeek-V4.1-Flash
  at 552B. The same laboratory's DeepSeek-V4, between them, used a
  1T-token dense warm-up without saying why (LIT-139). No group has
  compared the two schedules, so the instruction rests on runs that
  succeeded, not on a comparison that came out one way.
implementations:
- DeepSeek-V4.1-Flash
- NSA (27B research model)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md), and Yuan et al. (2025), [LIT-143](../literature.d/LIT-143.md).
  DeepSeek-V4.1-Flash trained its learned-indexer sparse attention from
  scratch at 64K "without any dense attention warmup stages", for 45T
  tokens "with no instability". NSA trained natively sparse from the first
  step and beat full attention on seven of nine benchmarks at 27B. The warm-up [SOTA-138](SOTA-138.md)
  names comes from retrofitting ([LIT-142](../literature.d/LIT-142.md)), and V4's pretraining warm-up is
  unexplained. Nobody has compared warm-up against none.
---


# SOTA-465: Train sparse attention from scratch without a dense-attention warm-up, and keep the warm-up for retrofitting an indexer onto a trained dense model

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md) — §1 and §4.2.2. Yuan et al. (2025),
[LIT-143](../literature.d/LIT-143.md) — §5.1 (Figure 4, Table 1) and §6.1.

## The practice

When a sparse-attention model is trained from scratch, start it sparse.
Do not spend the first stretch of pretraining on dense attention so that
the selection has something to learn from. A dense warm-up belongs to
the retrofit case: a model already trained with dense attention gets a new
indexer, and the indexer is fitted to that model's attention before
sparsity is switched on.

The instruction comes from [LIT-877](../literature.d/LIT-877.md). DeepSeek-V4.1-Flash trains
"from scratch with sparse attention at a sequence length of 64K", with
"no dense attention warmup stages". It uses a learned top-k indexer of
the kind [SOTA-138](SOTA-138.md) describes, shared across layers, at 552B backbone
parameters for 45T tokens, and reports training "with no instability".
That is the first published run of a learned-indexer sparse attention
pretrained without a dense phase, and the one closest to the instruction.

[LIT-143](../literature.d/LIT-143.md) is the evidence that native sparse training can match dense
attention at all. NSA trained a 27B model sparse from the first step for
270B tokens at 8K, then extended it to 32K, alongside a full-attention model
on the same data. NSA's pretraining loss was lower throughout, and it
scored higher on seven of nine benchmarks (average 0.456 against 0.443,
one run each). Its
selection is not a separately trained indexer, though: block importance
comes from the attention scores of its own compression branch, so nothing
has to be fitted to a dense distribution first.

## Why the warm-up exists where it does

DSA ([LIT-142](../literature.d/LIT-142.md)) introduced the warm-up as a retrofit step. Its indexer was
new on V3.1-Terminus, a trained dense model. For 2.1B tokens it trained
alone, with everything else frozen, to match the summed dense attention
by a KL loss, and only then was sparsity switched on. The target of that
warm-up *is* the dense attention distribution, so in a retrofit the
dense phase comes with the method. The same paper's sparse-stage loss
aligns the indexer to the main attention over the selected tokens only,
which needs no dense pass. DeepSeek-V4 ([LIT-139](../literature.d/LIT-139.md)) kept a dense phase of 1T
tokens in pretraining, longer for Pro, with no reason given.

## Conditions

- **Untested, not shown unnecessary.** Nobody has trained the same model
  both ways. Two runs succeeding without the warm-up show it is not
  required for training to work. They do not show it buys nothing in the
  final model
- **The closest test points the other way, weakly, and is about something
  else.** NSA's §6.1 tried 1,000 steps of full attention before switching
  to a heuristic, parameter-free block selector, on a 3B model. It reports
  only that the alternatives "exhibited inferior loss" to NSA, and the
  warm-started arm has no curve of its own in Figure 7. That warm-up fed a
  selector that learns nothing, so it says nothing about a learned indexer
- **How V4.1's indexer is trained is not stated.** The report gives no
  indexer objective. DSA's selected-set KL loss would work without a dense
  pass, but whether V4.1 uses it is not said
- **Both runs come from DeepSeek**, which also shipped the warm-up in V4
  between them
- **Retrofits keep the warm-up.** An indexer bolted onto a trained dense
  model has no other signal to start from, and [SOTA-138](SOTA-138.md)'s recipe stands
  there

## What this does not say

**It does not contest [SOTA-138](SOTA-138.md).** That practice's instruction, train
sparse attention natively with a learned top-k indexer, stands. This one
narrows the clause about the warm-up to the case where the record has
evidence for it.

**It does not say the warm-up is harmful.** No result in the record
favours either schedule in a from-scratch run of a learned indexer.

## Known implementations

- DeepSeek-V4.1-Flash: sparse from the first step at 64K, extended to 1M
  at 34T tokens
- NSA's 27B research model: sparse from the first step, with a different
  selection mechanism
