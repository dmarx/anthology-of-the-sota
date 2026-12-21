---
number: 602
status: Proposed
formerly:
- SOTA-tmpwldmw
promote_when: >-
  A study that takes a published comparison in which one side was scored as
  a checkpoint average and the other as released, re-scores it with the
  treatment matched (averaging the baseline's own final checkpoints, or
  scoring the new model's final one), and reports whether the gap or the
  ordering moves, with seeds or a stated evaluation-noise band. A second
  report that averaging raises a model's own score does not count: that is
  the premise, and LIT-684 already measures it. Nor does another instance of
  the asymmetry, which shows the defect occurs without measuring what it
  costs.
consensus: unassessed
consensus_note: >-
  Not assessed against the field. The size of the effect the instruction
  guards against is one group's measurement (LIT-684), on its own models,
  with no seeds. How often published comparisons score their own model as
  an average and the baselines as released has not been counted; the record
  holds one instance, OpenELM (LIT-865), Table 4.
title: 'Score every model in a comparison under the same checkpoint treatment, or report the final and the averaged checkpoint side by side'
version: 1
tags:
- analysis-and-evaluation
- training-optimization
date: '2026-12-10'
source:
# LIT-684 measures how far a uniform average of recent checkpoints moves
# benchmark scores against the latest checkpoint of the same run, which is
# the size of the bias an asymmetric comparison carries. It does not study
# comparisons between models.
- LIT-684
# introduced_by deliberately empty (ADR-053). The instruction is the record's
# own, written in NOTE-429 (R4) from the defect in OpenELM's Table 4. The
# record looked and found no paper that states it.
extends:
- SOTA-313
implementations: []
summary: >-
  An average of a run's last checkpoints is a different model from its
  final checkpoint, and it scores differently. On a constant-learning-rate
  run, [LIT-684](../literature.d/LIT-684.md) measured a uniform average of recent checkpoints at 1 to 7
  points above the latest one on four benchmarks, at sizes from 1.3B/13B to
  20B/200B MoE, which is the size of the gaps new models are usually
  credited with. Early in training the same average scored up to 4.6 below.
  So a comparison that averages one side and not the other has added an
  unmeasured term to its gap. OpenELM ([LIT-865](../literature.d/LIT-865.md)) is the instance in the
  record. One source for the effect size, no seeds.
---
<!-- pattern-ok-file: retired-citations SOTA-408, SOTA-415 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-602: Score every model in a comparison under the same checkpoint treatment, or report the final and the averaged checkpoint side by side

## What to do

When a new model is compared with baselines, apply the same checkpoint
treatment to every model in the table:

1. If your model is scored as an average of its last few checkpoints (or an
   EMA, or any other merge of the trajectory), score each baseline the same
   way where its intermediate checkpoints are released, or say that they
   are not.
2. If the baselines can only be scored as released, also report your own
   model's final, unaveraged checkpoint, beside the averaged one, on the same
   harness.
3. Say in the table caption which treatment each row received.

This is [SOTA-313](SOTA-313.md)'s rule carried from inference to training. [SOTA-313](SOTA-313.md) found
that the decision procedure run at inference (greedy, chain of thought,
uncertainty routing) decides which of two models wins on MMLU ([LIT-510](../literature.d/LIT-510.md)), so
the procedure is part of the comparison. Checkpoint treatment is the same
kind of choice, made after training instead of at inference, and it moves
the score by the same order of amount.

## Why

**An averaged checkpoint is a different model, and it scores differently.**
Li et al. ([LIT-684](../literature.d/LIT-684.md)) average about ten recent checkpoints of a
constant-learning-rate run and score the average against the latest
checkpoint. At 1.3B/13B MoE, HumanEval goes 31.1 → 36.6, BBH 50.8 → 56.5,
MMLU 65.9 → 68.5 and GSM8K 65.1 → 70.1. At 20B/200B the gains are smaller,
59.8 → 66.5, 85.2 → 87.4, 84.6 → 85.6 and 87.0 → 89.3. A dense 70B goes from
85.9 to 91.3 on GSM8K (values read from the paper's bar labels, as [LIT-684](../literature.d/LIT-684.md)'s
entry records them; one run each). Those are the gaps by which new models
are credited over their baselines.

**The term can have either sign.** In the same paper, early in training (204B
tokens) an average over checkpoints spaced 32B tokens apart scored 4.6 below
the unmerged checkpoint, and late in training the choice of weighting and
spacing spanned only 0.25 to 0.5 points ([LIT-684](../literature.d/LIT-684.md)). So an asymmetric
comparison is not merely flattering to one side; its error has a sign that
depends on where in the schedule the average was taken, which a reader
cannot recover.

**The instance.** OpenELM ([LIT-865](../literature.d/LIT-865.md), Table 4) scores itself as the average of
its last five checkpoints, 5k steps apart, and OLMo, MobiLlama and the other
baselines as released. It leads OLMo-1.2B by 1.28 points on seven zero-shot
tasks, 2.36 on the OpenLLM five and 1.72 on LLM360's eight. Its own text says
the average is "comparable or slightly better" than the final checkpoint,
from a figure with no tabulated numbers, so the share of each lead that the
treatment supplies is unknown, and the paper does not report the final
checkpoint's scores beside the averaged ones.

## Conditions

**The effect size comes from a constant-learning-rate run.** [LIT-684](../literature.d/LIT-684.md)'s large
gains are against an unannealed checkpoint, where averaging does part of
what a decay would. At the end of a cosine or other decay, which is where
OpenELM averaged, the effect is expected to be smaller, and no paper in the
record measures it there. The instruction does not depend on the size; the
urgency does.

**One source, its own models, no seeds.** [LIT-684](../literature.d/LIT-684.md)'s architecture and data
are private, the composite metrics' weights are not given, and the
benchmark values are bar labels. No paper in the record re-scores a
published cross-model comparison with the treatment matched, which is what
`promote_when` asks for.

**Released checkpoints limit what can be matched.** Matching is only
possible where the baseline's intermediate checkpoints are public (OLMo's
are). Where they are not, the second option, reporting your own final
checkpoint beside the average, is the one available.

**Not a claim about averaging itself.** Whether to average, and how, is
[SOTA-408](SOTA-408.md) and [SOTA-415](SOTA-415.md). This practice says only that a comparison applies
whatever was chosen to every row.

## Source

Li et al. (2025), [LIT-684](../literature.d/LIT-684.md) — the size of the averaging effect.

## Known implementations

-
