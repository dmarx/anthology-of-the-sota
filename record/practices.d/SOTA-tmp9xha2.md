---
status: Deferred
promote_when: >-
  A reading of BOND (LIT-tmp6wivb) that finds its comparisons controlled,
  or a second group comparing a BOND-trained policy, sampled once, against
  best-of-N sampling from the starting policy with the same reward model and
  N, and against another RLHF method at matched KL, scored by a judge other
  than that reward model, with more than one run per arm. What would not
  count: another model report that lists BOND in its recipe, as Gemma 3
  does, or a gain in the training reward model's own score.
consensus: unreplicated
consensus_note: >-
  One group. BOND is from Google DeepMind authors, and the record's one
  adopter, Gemma 3 (LIT-868), is the same lab and names only an "improved
  version". No other group in the record uses it or disputes it.
title: 'Distil the best-of-N distribution into the policy during RLHF instead of sampling N responses at inference'
version: 1
tags:
- adaptation-and-tuning
- inference-optimization
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-868 (Gemma 3, §3) is adoption: its RL phase is "based on improved
# versions of BOND, WARM, and WARP", with no ablation of any of them.
- LIT-868
introduced_by:
# BOND (Sessa et al., 2024), registered from its abstract and not read.
- LIT-tmp6wivb
implementations:
- Gemma 3
summary: >-
  Sessa et al. (2024), [LIT-tmp6wivb](../literature.d/LIT-tmp6wivb.md), adopted by Gemma 3 ([LIT-868](../literature.d/LIT-868.md)). Rather
  than sampling N responses at inference and keeping the one the reward model
  scores highest, train the policy so that its own samples follow the
  best-of-N distribution, by distribution matching under the Jeffreys
  divergence with an iterated moving anchor. The abstract claims it beats
  other RLHF algorithms on summarization and Gemma. Deferred: the paper is
  registered from its abstract, and the record's other evidence is one
  adoption by the same lab.
---
<!-- inactive-ok-file: LIT-tmp6wivb, SOTA-tmpbng4l — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp9xha2: Distil the best-of-N distribution into the policy during RLHF instead of sampling N responses at inference

## What to do

Filed at the record's owner's decision as a method in use, not as a finding
([DP-006](../../docs/design-principles.md#dp-6)). As its origin describes it ([LIT-tmp6wivb](../literature.d/LIT-tmp6wivb.md), from the abstract):

Use the RLHF stage to make the policy imitate best-of-N selection. The
target is the distribution of the highest-reward response among N samples
from a reference policy under the reward model; the policy is trained to
match it by minimizing the Jeffreys divergence, a mix of forward and reverse
KL, to balance covering the target's modes against seeking them. Iterate,
with the reference moved forward to the current policy each round, to reach
the effect of a large N from small ones. At inference, sample once.

## Why

Best-of-N is a strong and simple way to use a reward model at inference,
and it costs N generations per query. BOND moves that cost into training
([LIT-tmp6wivb](../literature.d/LIT-tmp6wivb.md), abstract). The record holds the best-of-N side: [SOTA-tmpbng4l](SOTA-tmpbng4l.md)
recommends drawing many samples and keeping one that a checker passes,
where the deployed system has such a checker, and [SOTA-280](SOTA-280.md) takes the
majority answer over sampled reasoning paths. Where the selector is a
learned reward model rather than a checker, and inference must cost one
sample, BOND is the alternative.

Best-of-N against a learned reward is also bounded: true reward rises and
then falls with the KL the selection spends, and best-of-n's KL from the
starting policy is fixed by N ([LIT-795](../literature.d/LIT-795.md), one environment, synthetic labels).
A policy distilled toward best-of-N inherits that ceiling for the N it
targets; the iterated form reaches larger effective N and so spends more KL.

Gemma 3's RL fine-tuning phase is "based on improved versions of BOND,
WARM, and WARP" ([LIT-868](../literature.d/LIT-868.md), §3). That is adoption by the lab that wrote the
method; the report gives neither the improvement nor any ablation.

## Conditions

**The record has not read the evidence.** BOND's comparisons, its N, its
reward models, the judge of its summarization results and the number of
runs are known here only as the abstract states them.

**It distils the reward model's choice, flaws included.** Best-of-N
selection is only as good as the scorer. Where an exact checker exists,
sampling against it at inference keeps the checker's guarantee, which
[SOTA-tmpbng4l](SOTA-tmpbng4l.md) relies on; a policy trained to imitate the selection does not
carry that guarantee into a query whose answer it gets wrong.

**It is a training cost.** Each training example needs N reference samples
scored by the reward model; the iterated form repeats that per round. The
saving is at inference, so it pays where queries are many.

**Diversity.** A policy matched to best-of-N with mode-seeking weight
concentrates its samples, which the record elsewhere finds lowers pass@k
after RL ([SOTA-210](SOTA-210.md)). Whether BOND's Jeffreys mix avoids that is a question
for its reading.

## Source

Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §3, adoption. Read in full: [NOTE-442](../notes.d/NOTE-442.md).
Sessa et al. (2024), [LIT-tmp6wivb](../literature.d/LIT-tmp6wivb.md) — BOND, the origin; registered from its
abstract.

## Known implementations

- Gemma 3 ("improved version", unspecified)
