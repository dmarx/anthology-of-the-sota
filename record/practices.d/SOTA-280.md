---
number: 280
status: Active
formerly:
- SOTA-tmp9d9au
consensus: emerging
consensus_note: >-
  One group, one paper, but across four model families and five benchmarks,
  and the technique is widely reimplemented under this name. Not `converged`:
  no production report in the record trains or serves under it, and the
  compute cost means plenty of deployments reasonably decline it.
title: 'Sample several reasoning paths and take the majority answer rather than decoding one greedily'
version: 1
tags:
- in-context-learning
- inference-optimization
date: '2026-09-21'
source:
- LIT-468
introduced_by:
- LIT-468
extends:
- SOTA-279
implementations: []
summary: >-
  Wang et al. (2022), [LIT-468](../literature.d/LIT-468.md) — replace greedy decoding with
  sample-and-marginalize: GSM8K +17.9, SVAMP +11.0, AQuA +12.2. Five or ten
  paths recover most of it, which is the whole cost question.
compared_against:
- SOTA-tmpbng4l
---
<!-- inactive-ok-file: SOTA-tmp1cffj, SOTA-tmpbng4l — Proposed; cited as related work, its status noted where it bears -->

# SOTA-280: Sample several reasoning paths and take the majority answer rather than decoding one greedily

## Source

Wang et al. (2022), [LIT-468](../literature.d/LIT-468.md) — [ARXIV-2203.11171](https://arxiv.org/abs/2203.11171),
read as [NOTE-217](../notes.d/NOTE-217.md).

## What to do

Keep the chain-of-thought prompt exactly as it is. Change the decoding:
sample several reasoning paths instead of taking the greedy one, extract each
path's final answer, and return the most frequent.

That procedure is self-consistency, which [LIT-468](../literature.d/LIT-468.md) introduced as a drop-in
replacement for greedy decoding under a chain-of-thought prompt. Across four
model families (UL2, GPT-3/Codex, LaMDA-137B, PaLM-540B) it raised GSM8K by
17.9 points, SVAMP by 11.0, AQuA by 12.2, StrategyQA by 6.4 and
ARC-challenge by 3.9 over greedy chain-of-thought decoding.

**Start at five or ten paths.** That is the authors' own guidance and it is
the practical content — performance saturates quickly, so the marginal path
stops paying well before the budget does.

## Why it works, and what that implies

A hard problem admits several routes to one correct answer, while wrong
answers tend to be reached idiosyncratically. Agreement between independent
derivations is therefore evidence, and a single greedy path offers no such
check — it is exposed both to local optimality and to the luck of one sample.
It is ensembling without an ensemble.

The implication worth carrying: **it counts answers, not reasoning.** The
by-products the authors report — calibration and an uncertainty estimate —
come from the answer distribution, not from the traces being any better.

## Conditions

- **The task needs a determinate, extractable final answer** to compare
  across samples. Arithmetic and multiple choice qualify; open-ended
  generation does not, and the paper does not claim it.
- **Cost is linear in paths** and is the one limitation the authors name.
  Five or ten is the source's rule of thumb. [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) carried majority
  voting to 10,000 samples on 128-problem subsets of GSM8K and MATH with
  Llama-3 8B and 70B: it stops improving at about 100 samples, and on MATH
  with the 8B model it ends at 41.41% while 98.44% of problems have a
  correct sample. Past the plateau more paths buy nothing; where the model
  reaches the right answer in only a small share of samples, the vote
  returns the commoner wrong one however many are drawn. Weighting the vote by an outcome reward model does not rescue it: in all four panels of [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md)'s Figure 7 (Llama-3 8B and 70B, GSM8K and MATH), the reward-weighted vote tracks the plain one. Weighting by likelihood was not tested.
- **Sampling must be diverse enough** to produce genuinely different paths,
  or this degenerates to greedy decoding at `N` times the price.
- **It does not make the traces trustworthy.** The authors note models
  sometimes generate nonsensical reasoning paths, and [LIT-467](../literature.d/LIT-467.md)'s error
  analysis found correct answers reached through incorrect chains. An
  evaluation that reads a trace as an explanation is not rescued by this —
  see [SOTA-278](../practices.d/SOTA-278.md).
- **Two of the four models are not public**, so part of the evidence is not
  directly reproducible; the authors supply prompts and two public Codex
  engines.

## Relation to the neighbours

Extends [SOTA-279](../practices.d/SOTA-279.md) by changing how its output is read rather than what
it is asked. Being a sampling algorithm, it also files under
`inference-optimization`, whose blurb names them.

It composes with [SOTA-281](../practices.d/SOTA-281.md) in principle — nothing requires the
sampled chains to come from exemplars rather than a trigger sentence — but
that pairing is not what either paper measured, and the record should not
imply it was.

Where a checker can judge each answer, [SOTA-tmpbng4l](SOTA-tmpbng4l.md) replaces the vote with the checker: on the same 10,000-sample pools [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) found the vote flat from about 100 samples while coverage kept rising.

Markovian RSA ([SOTA-tmp1cffj](SOTA-tmp1cffj.md)) spends 440K–740K generated tokens per problem on aggregating candidates across rounds instead of voting over them, and was never compared with this practice at matched tokens; that comparison is its promotion condition.
