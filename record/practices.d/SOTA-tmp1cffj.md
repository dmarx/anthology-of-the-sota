---
status: Proposed
promote_when: >-
  A comparison at matched total generated tokens, on the same model,
  between tail-carrying aggregation and the baselines it has to beat:
  majority voting over independent samples (SOTA-280), full-chain
  aggregation (τ = β), and a single rollout given the same budget, on more
  than two 30-problem benchmarks, with the single-rollout baseline stated
  for the same checkpoint and token budget. For the training half, the same
  base trained with and without aggregation prompts and run under the same
  procedure. What would not satisfy it: another sweep of the method's own
  settings, or a gain over one rollout at twenty times its tokens.
consensus: unreplicated
consensus_note: >-
  One group, one model, two small benchmarks, one run (LIT-867). The
  method combines Recursive Self-Aggregation (LIT-tmpkmoag) with the
  Markovian Thinker's bounded carry-over (LIT-tmpgf5j9); both are
  registered from their abstracts and unread. PaCoRe (arXiv 2601.05593), also not in the record, bounds
  the aggregation context another way. Not assessed beyond that.
title: 'For test-time compute, aggregate candidate solutions over rounds while carrying forward only a fixed-length tail of each, and train the model on aggregation prompts'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- in-context-learning
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B), §VI: the method (Markovian RSA), its training
# construction, the configuration sweep of Table XII with its token costs,
# the C = 1 control, the τ = 4K against 8K comparison, and Figure 11's
# uncontrolled comparison with a model not trained for it.
- LIT-867
introduced_by:
# Markovian RSA is LIT-867's. Its parts, RSA (LIT-tmpkmoag) and the
# Markovian Thinker (LIT-tmpgf5j9), are registered separately and cited
# in the body.
- LIT-867
implementations: []
summary: >-
  Generate N candidates, keep the last τ tokens of each, and in each later
  round have the model write a new solution from the problem and C random
  tails; the aggregation prompt stays bounded by |q| + Cτ however long the
  candidates reason. ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md)), trained on such prompts, reaches
  91.9 on AIME'25 and 89.6 on HMMT'25 against 88.3 and 82.7 for one
  rollout, at about 740K generated tokens per problem. No baseline at
  matched tokens, majority voting included, and one run.
---
<!-- inactive-ok-file: LIT-tmpgf5j9, LIT-tmpkmoag — Deferred; cited as related work, its status noted where it bears -->

# SOTA-tmp1cffj: For test-time compute, aggregate candidate solutions over rounds while carrying forward only a fixed-length tail of each, and train the model on aggregation prompts

## What to do

Markovian RSA ([LIT-867](../literature.d/LIT-867.md), §VI-A), with population N, aggregation width C,
rounds T, per-candidate reasoning budget β and tail length τ:

1. **Round 0.** Sample N independent candidates, each with at most β
   reasoning tokens.
2. **Keep only the tail.** Reduce each candidate's reasoning to its last
   τ tokens.
3. **Rounds 1…T.** For each of N new candidates, sample C tails from the
   previous round at random, put them with the problem in a prompt asking
   for the best solution, and generate a new candidate under the same
   budget β. Reduce it to its tail.
4. **Answer** from the final round's candidates.

The two halves are older. Recursive Self-Aggregation ([LIT-tmpkmoag](../literature.d/LIT-tmpkmoag.md))
introduced the loop of steps 1 and 3, refining a population of reasoning
chains by having the model aggregate random subsets of it round after
round, with full chains in the prompt, and proposed RL that trains the
model to aggregate. The Markovian Thinker ([LIT-tmpgf5j9](../literature.d/LIT-tmpgf5j9.md)) introduced
reasoning that conditions on a bounded state, resetting the context at the
end of each fixed-size chunk and keeping only a short carry-over. Step 2,
passing each candidate's tail instead of its whole chain, is how [LIT-867](../literature.d/LIT-867.md)
joins them.

ZAYA1-8B's default is (N, C, T) = (16, 4, 2) with τ ≤ β/2. The paper
recommends β = 16K, τ = 4K for deployment and reserves β = 40K for
capability tests.

**Train for it.** Build aggregation examples from existing multi-rollout
reasoning data: for each problem, sample C of the teacher's rollouts, take
their tails, and have the teacher write an aggregated solution, which
becomes the SFT target (§VI-B). In RL, mix aggregation prompts into the
ordinary prompt stream with the ordinary verifiable reward, built from
expert rollouts or the policy's own earlier rollouts. No special RL
machinery is needed.

## Why

**The context stays bounded.** Full-chain RSA (the τ = β case) puts C
whole reasoning chains into each aggregation prompt; at β = 40K and C = 4
that is up to 160K tokens per prompt. With τ = 4K it is 16K (§VI-C(g)).
Every round decodes N candidates in a batch, each capped at β, and no
stage attends over the whole reasoning history. The authors report that a
light configuration (N = 8, β = 8K, τ = 4K) finished in about 0.4× the
wall-clock time of one long rollout on their serving stack, with no
accuracy given for it (§VI-C(j)).

**What ZAYA1-8B measured** ([LIT-867](../literature.d/LIT-867.md), Table XII; N = 16, C = 4, T = 2,
temperature 1, scored as mean correctness over the final round's
candidates, one run):

| β | τ | AIME'25 | HMMT'25 | generated tokens per problem |
|---|---|---|---|---|
| single rollout (Table XI) | — | 88.3 | 82.7 | not stated |
| 8K | 4K | 86.5 | 80.8 | — |
| 16K | 4K | 88.8 | 87.1 | about 440K |
| 40K | 4K | 91.9 | 89.6 | about 740K |
| 40K | 8K | 90.8 | 89.2 | — |

A longer tail did not help at β = 40K. The C = 1 control, in which each
candidate continues only from its own tail, scored 82.1 and 75.0, but at
T = 4 rather than 2, so it differs in rounds as well as in aggregation;
the 4.4 and 5.8 points the paper attributes to aggregation (§VI-C(f))
carry that confound. On LiveCodeBench-v6 the 40K/4K setting took 65.0 to
69.2, and a variant that passes a finished candidate's answer instead of
its tail reached 71.1 (Table XI). On APEX-shortlist, T = 8, N = 32,
β = 32K took 32.2 to 51.8 at about 5.5M generated tokens per problem
(Table XIII).

**Training on aggregation prompts is offered as why it works for this
model.** [LIT-867](../literature.d/LIT-867.md)'s Figure 11 (bar labels) runs ZAYA1-8B and
Qwen3-4B-Thinking-2507 under the same 16K/4K procedure: ZAYA1-8B rises
from 0.81 to 0.89 on AIME'25 and from 0.69 to 0.87 on HMMT'25, Qwen3-4B
from 0.81 to 0.82 and 0.56 to 0.57. The authors say themselves that the
models differ in architecture, data and recipe, so the gap is not a
controlled test of the training.

## Conditions

- **No baseline at matched tokens.** At 440K–740K generated tokens per
  problem, a single rollout capped at 40K is outspent at least eleven- to
  eighteen-fold. Majority voting
  ([SOTA-280](SOTA-280.md)) over the same budget is the obvious comparison and is not
  run; the paper's own taxonomy lists parallel sampling as the T = 0
  case and reports no result for it. Nor is full-chain RSA compared at
  matched cost ("left for future work"). Until one of these is run, the
  table shows that spending far more tokens helps, not that this is the
  way to spend them.
- **The single-rollout baseline is uncertain.** Table XI gives 88.3 and
  82.7 for ZAYA1-8B with one rollout; Figure 11's bars give 0.81 and 0.69
  for ZAYA1-8B without test-time compute, at a 40K final-response budget.
  The paper does not reconcile them. Against Table XI, the recommended
  16K/4K setting gains 0.5 points on AIME'25 and 4.4 on HMMT'25; against
  Figure 11, 8 and 18.
- **The cheapest setting lost.** At β = 8K both benchmarks fell below the
  single rollout (86.5 against 88.3, 80.8 against 82.7).
- **Small benchmarks, one run.** AIME'25 and HMMT'25 have 30 problems
  each; a point is a third of a problem. The scores average 16 final
  candidates, which smooths sampling noise and not run-to-run variance.
- **Checkpoint.** These numbers are on the checkpoint before behavioral RL,
  not the released model.
- **The answer is read per candidate.** Scores are mean correctness over
  final-round candidates, not a vote over them; voting over the final
  round may add more, and is not tested.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, §VI, Tables X–XIII,
Figure 11.

## Known implementations

- ZAYA1-8B's test-time compute mode ([LIT-867](../literature.d/LIT-867.md)).
