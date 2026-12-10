---
status: Proposed
promote_when: >-
  A second group sweeping denoising steps and acceptance leniency together
  for a general-purpose diffusion drafter, with repeated samples and error
  bars on the frontier, against two baselines at matched accuracy: the same
  drafter at one step, and a drafter trained for the verifier and verified
  exactly; in a serving engine with the batch size stated. What would not
  satisfy it: another frontier drawn through single samples, or a joint
  frontier compared only with the same drafter at one step, which is the
  weak baseline the evidence already beats.
consensus: unreplicated
consensus_note: >-
  One paper (LIT-tmpu956o), two drafter-verifier pairs swept in full and a
  shared-verifier comparison, all on one H200. Lossy speculative decoding
  has other users in the record (Medusa's typical acceptance, DistillSpec's
  lenience functions, LIT-tmpjaeqc), but none varies the drafter's
  denoising steps, so none bears on the joint sweep.
title: 'With a general-purpose diffusion LM as drafter, and only where a lossy decoder is acceptable, sweep its denoising steps and the acceptance leniency together and choose from the joint frontier in both latency and throughput'
version: 1
tags:
- inference-optimization
- generative-modeling
- few-step-generation
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmpu956o (Tale of Two Tradeoffs) measures the frontiers (Figures 4,
# 5, 7-11), the block-size ablation (Appendix G.2) and the one-step-trained
# drafter that does not benefit (Appendix G.5).
- LIT-tmpu956o
introduced_by:
# The lenience knob is Leviathan et al.'s (LIT-376, Appendix A.5); sweeping
# it jointly with a diffusion drafter's steps is first stated here.
- LIT-tmpu956o
extends:
- SOTA-227
implementations: []
summary: >-
  Zorel et al. (2026), [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md). A standalone diffusion LM in the
  drafter's seat has two speed-quality knobs: the denoising steps it takes
  per block, and how far the verifier relaxes acceptance toward the draft.
  On two drafter-verifier pairs and three benchmarks, several step counts
  share the measured frontier: few steps with strict acceptance at the
  accurate end, more steps with lenient acceptance at the fast end. It
  does not hold for a drafter trained for one-step drafting. Plots only,
  one sample per problem, one H200.
---
<!-- inactive-ok-file: SOTA-tmpbo4ly, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp4f8ed: With a general-purpose diffusion LM as drafter, and only where a lossy decoder is acceptable, sweep its denoising steps and the acceptance leniency together and choose from the joint frontier in both latency and throughput

## What to do

When the drafter is a diffusion LM trained as a standalone model (Dream,
DiffusionGemma, SDAR) rather than for this verifier, and your application
can accept output that is not the verifier's distribution:

1. Run block speculative decoding ([SOTA-227](SOTA-227.md)), with the drafter denoising
   each block in K steps and recording the probability vector each token
   was sampled from.
2. Relax acceptance by a leniency parameter, from exact (λ = 0) to
   accepting every draft token (λ = 1).
3. Measure accuracy, latency per problem and tokens per second over a grid
   of K and leniency **together**, and pick your operating point from the
   non-dominated set. Do not fix K = 1 and sweep leniency alone, and do not
   tune K at exact acceptance alone.
4. Report the frontier in both latency and throughput. Each alone can be
   flattered by output length: throughput by generating unneeded tokens,
   latency by generating fewer ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), §4.2).

If you need the verifier's output exactly, stop at λ = 0: the rule stays
exact for a multi-step draft as long as each token is checked against the
vector it was sampled from ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Proposition 2).

## Why

**The two knobs cover opposite ends of the frontier.** A diffusion model
alone is fast and plateaus below the verifier: Dream-7B scores 79.8 on
GSM8K against Qwen2.5-32B's 95.0 ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Table 1). Speculative
decoding is accurate and covers only a narrow band of speeds. More
denoising steps make a better draft and a slower round: on Dream-7B →
Qwen2.5-32B, the drafter-verifier distance fell from 0.566 at K = 1 to
0.360 at K = 4, so lossless acceptance rose from 0.434 to 0.640, while a
drafting round took about 36, 62, 88 and 112 ms against a verifier round
of about 38 ms (Appendix F.4, Figure 6, 50 questions, read from the plot).
Leniency buys acceptance at a cost in quality. Low K with strict
acceptance held the accurate end of every measured frontier, and higher K
with lenient acceptance the fast end (Figure 4).

**Measured, several step counts share every frontier.** On Dream-7B →
Qwen2.5-32B on GSM8K, the verifier alone sits near 95% at about 9.5 s per
problem and 30 tokens/s, and the frontier reaches about 95% at about 3 s
and 90–100 tokens/s using K = 1–2, roughly 3× in both units ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md),
Figure 4a, read from a log-scale plot). The pattern held for
DiffusionGemma-26B-A4B → Gemma-4-31B on GPQA Diamond and on HumanEval, for
two relaxation rules (a modified Cactus in the main figures, linear
interpolation in Figures 7b and 8b, "qualitatively similar"), and across
block sizes of 32, 64, 128 and the whole remaining canvas (Appendix G.2).

**Steps repair what leniency breaks.** In Appendix H's examples a GSM8K
derivation correct at K = 1, λ = 0 ends with a wrong answer at λ = 0.4 and
degenerates into a repeated "in" at λ = 0.6; K = 2 at λ = 0.4 and K = 4 at
λ = 0.6 are correct. These are selected examples.

**Against its own one-step frontier the gain is large.** SDAR-8B drafting
for Qwen3-8B collapses toward zero accuracy at K = 1 under all but the
strictest acceptance; with K and leniency varied together it reaches about
85% on GSM8K at about 1.25 s and 150 tokens/s (Figure 5, read from the
plot). That is the paper's "significantly extends", and K = 1 is a weak
baseline for a model never trained to draft in one step.

## Conditions

**Not for a drafter trained to draft.** Uno, distilled for one-step
drafting, gained nothing on its frontier from K = 2 or 4 ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md),
Appendix G.5, one model, an incomplete K = 4 sweep). DFlash and DSpark
cannot take more than one step, and on HumanEval lossless DFlash, about 84%
at 0.8 s, sits above and to the left of every SDAR point, whose best is
about 85% at 1.9 s (Figure 5, read from the plot). Only on the GSM8K
latency panel does SDAR reach a region the trained drafters do not, and
that region is below their lossless accuracy. With a trained drafter,
verify exactly ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)): leniency bought it little speed for most of
its accuracy.

**Every number is a plot reading from single samples.** One completion
per problem on 164 to 500 problems, where the standalone baselines'
standard errors are 0.8 to 3.9 points, and no frontier carries an error
bar. A frontier drawn through the best of many noisy points is biased
upward. On GPQA the speculative points' 73–77% against the verifier's 73%
is within one standard error. The text states no speedup.

**One GPU, batch unstated.** One H200, Hugging Face checkpoints, no stated
batch size or serving framework, verifiers sampling at temperature 0.7 or
1.0. Whether a multi-step draft's extra compute stays hidden at larger
batch is untested, and at K = 1 Dream-7B's round already costs about as
much as the 32B verifier's.

**Benchmarks were chosen after the baselines were seen.** A pair was
dropped where drafter and verifier scored almost the same or the drafter
was below chance (§4.1).

**Leniency is a quality decision.** Which relaxation to use is [SOTA-tmpbo4ly](SOTA-tmpbo4ly.md): linear interpolation is the per-token optimum under a total-variation budget, and untested against the others on accuracy. Per-token distance from the verifier
is the paper's quality proxy, and §3.3 says it is "not obvious" how it
translates to downstream accuracy. Measure accuracy on your task at your
operating point.

## Source

Zorel et al. (2026), [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md) — Speculative Diffusion is a Tale of Two
Tradeoffs. The reading is [NOTE-tmpw841k](../notes.d/NOTE-tmpw841k.md).

## Known implementations

-
