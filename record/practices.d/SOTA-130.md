---
number: 130
status: Proposed
promote_when: >-
  A head-to-head of RLVR-on-base against SFT-then-RLVR from the same base
  and the same data, on a base whose pre-RL reasoning behaviour is reported.
  LIT-167 makes *which base* the live variable, so a result that does not
  control for it cannot settle this.
consensus: contested
consensus_note: >-
  LIT-167 finds the base model already exhibits the behaviour the track
  attributes to RLVR, and the source itself ships the SFT path for the
  models it releases.
title: 'Skip the reasoning SFT stage and run RL with verifiable rewards directly on the base model'
short_label: "RL on base LM, skip SFT"
version: 4
history:
- version: 2
  date: '2026-09-07'
  note: >-
    Sourced to LIT-164 as well as LIT-130. The body already said Olmo 3
    "remains the source because it is the open, reproducible statement of the
    pathway" — correct, and written when a practice could name only one
    source. Under ADR-010 the origin of the pathway belongs in the list
    beside it. LIT-167 stays in contested_by. The recommendation is
    unchanged.
- version: 3
  date: '2026-09-09'
  note: >-
    Primary topic moved from `training-optimization` to
    `adaptation-and-tuning`, and `compared_against: SOTA-129` declared. This
    is a post-training pathway, and the two practices it is a variation of
    and rival to — SOTA-129 and SOTA-126 — both carry that topic. The
    mis-tag is why the relation could not be declared before: the chains
    hold `invariant = "primary_topic"`, so the wrong topic silently kept
    the edge out of the lineage. The recommendation is unchanged.
- version: 4
  date: '2026-10-01'
  note: >-
    `introduced_by` moved from LIT-130 to LIT-164. The body already said the
    pathway predates Olmo 3 and comes from R1-Zero; R1 (January 2025) applies
    RL directly to DeepSeek-V3-Base with rule-based rewards and no SFT stage,
    and calls itself the first open research to validate it. The
    recommendation is unchanged.
tags:
- adaptation-and-tuning
- reinforcement-learning
date: '2026-09-05'
source:
# The body says Olmo 3 "remains the source because it is the open,
# reproducible statement of the pathway" — true, and written when a practice
# could only name one. LIT-164 is where the pathway comes from, so under
# ADR-010 both belong. LIT-167 is the contest and stays in contested_by.
- LIT-130
- LIT-164
introduced_by:
# Was LIT-130 until the correction pass. Olmo 3 is the open, reproducible
# statement, not the first: DeepSeek-R1 (LIT-164, Jan 2025) applied RL
# straight to the base with no SFT stage and claimed it as the first open
# validation that reasoning can be incentivised that way.
- LIT-164
# The two pathways out of a pretrained base: SOTA-129 keeps the reasoning SFT
# stage, this one removes it. Rivals judged against each other, which is what
# the promotion condition asks someone to run.
compared_against:
- SOTA-129
contested_by:
- LIT-167
summary: >-
  Olmo Team (2025), [LIT-130](../literature.d/LIT-130.md) — the RL-Zero track: RLVR on the base model with
  no reasoning SFT in between, released as an open benchmark for studying RL
  rather than as the recommended recipe; a variation on [SOTA-129](SOTA-129.md) that the
  record keeps so the family of reasoning recipes can be traced.
---

# SOTA-130: Skip the reasoning SFT stage and run RL with verifiable rewards directly on the base model

## Source

Olmo Team (2025), [LIT-130](../literature.d/LIT-130.md) — the Olmo 3 RL-Zero track.

## What the track is

Take the pretrained base, skip the supervised stage on reasoning traces, and
run reinforcement learning with verifiable rewards straight away: a
rule-based verifier with reference answers for math, test cases for code, an
LLM judge for general chat. Olmo 3 releases four such 7B series with their
data and checkpoints so that RL algorithms, and the effect of pretraining
data on RL, can be studied from a clean start.

What the practice rests on is [LIT-130](../literature.d/LIT-130.md)'s statement of the track rather than a
measured win over the SFT path: Olmo 3 runs RLVR from the base in four
domain-focused series (math, code, instruction following, general chat),
decontaminates the RL-Zero data aggressively and checks it with negative
controls trained against random rewards, and frames the result as an
experimental pathway and an open benchmark for RL, not as its production
recipe.

## Why this is Proposed

The source itself calls the track experimental and positions
it as a benchmark, and the Think models Olmo 3 actually ships go through the
SFT stage ([SOTA-129](SOTA-129.md)). The idea predates Olmo 3: the "R1-Zero" style of training
is where the name comes from, and that work is now filed ([LIT-164](../literature.d/LIT-164.md)).
DeepSeek-R1 is where the pathway was first stated, and the record names it as
the origin: R1-Zero applies RL directly to DeepSeek-V3-Base "without relying
on supervised fine-tuning (SFT) as a preliminary step", with a rule-based
reward for accuracy and format, and the paper calls it the "first open
research to validate that reasoning capabilities of LLMs can be incentivized
purely through RL, without the need for SFT." It too ships the SFT path for
its production model — R1 adds cold-start data before RL to fix R1-Zero's
poor readability and language mixing — so neither the origin nor Olmo 3
offers this as the recommended recipe. Olmo 3 remains the source because it
is the open, reproducible statement of the pathway.

A second reason to stay *Proposed* arrived with the literature.
[LIT-167](../literature.d/LIT-167.md) finds that DeepSeek-V3-Base already exhibits the "Aha moment"
before any RL, and that Qwen2.5 bases reason without a prompt template — so
how much of the result belongs to skipping SFT, and how much to what the
base model already carried, is unsettled. "Run RLVR directly on the base" is
a claim whose answer may depend on which base. [LIT-119](../literature.d/LIT-119.md) cites the pathway to
mark the other direction one can go from [SOTA-129](SOTA-129.md): it removes the middle
stage, where the anti-curriculum ([SOTA-123](SOTA-123.md)) merges the first two.
