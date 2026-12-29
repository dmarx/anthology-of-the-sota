---
number: 474
status: Proposed
formerly:
- SOTA-tmple5w7
promote_when: >-
  A comparison of trained effort control against an alternative way of
  buying the same cost-accuracy range: a hard token budget, separate
  checkpoints trained at fixed penalties, or a different penalty schedule,
  at matched RL compute. The result must give accuracy at equal mean output
  tokens across the range. Or a second group reproducing the smooth control,
  including at effort values not used in training. A sweep of one model's
  own knob, which is what the source has, does not count a second time.
title: 'Train reasoning effort as a scalar in the prompt, with a length penalty that weakens exponentially as the requested effort rises'
short_label: "Scalar reasoning effort"
version: 1
tags:
- adaptation-and-tuning
- inference-optimization
- agents-and-environments
- reinforcement-learning
date: '2026-12-09'
source:
- LIT-877
introduced_by:
# The record holds no earlier report of an effort level trained into RL as a
# prompt scalar with an effort-indexed length penalty. Commercial APIs
# exposed effort tiers before this paper, without published methods.
- LIT-877
consensus: unreplicated
consensus_note: >-
  One lab's published method, DeepSeek-V4.1-Flash (LIT-877), shipped
  in its API as three tiers. Several commercial models expose effort or
  thinking-budget settings, but none in the record publishes how it was
  trained, so they are not counted.
implementations:
- DeepSeek-V4.1-Flash (API tiers low, high and max = effort 50, 75, 100)
summary: >-
  DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md). Prepend an effort level b from 1 to 100
  to the system prompt during RL. Sample responses at several levels per
  prompt and normalize advantages within each (prompt, effort) subgroup.
  Subtract a length penalty whose coefficient is k₀·exp(−(b − b_min)/τ).
  One checkpoint then spans effort 25 to 100: the eight-benchmark reasoning
  average goes from 67.1 to 76.3 and DeepSWE from 66.0 to 74.2, for about
  2.5× the tokens. No alternative control is compared.
---

# SOTA-474: Train reasoning effort as a scalar in the prompt, with a length penalty that weakens exponentially as the requested effort rises

## Source

DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md) — DeepSeek-V4.1-Flash, §5.1.4,
§5.3.2–5.3.3, Appendices B.2, B.3 and C.

## The practice

**Make effort an input, and train the model to respond to it.** During RL,
put a line in the system prompt asking for an effort level b between 1 and
100. For each training prompt, sample a group of responses at each of
several effort levels.

**Compare responses only with others at the same effort.** Rewards are
mean-centred within each (prompt, effort) subgroup. A short answer at low
effort never competes against a long answer at high effort. The model is
never taught that one effort level is better than another, only how to do
well at each.

**Let the length penalty carry the effort.** Each response loses
min(C_max, k(b)·ℓ/L_norm), where ℓ is its reasoning length. The coefficient
falls exponentially with effort, k(b) = k₀·exp(−(b − b_min)/τ). Raising b by
τ divides the penalty by e. k₀ sets the overall pressure toward brevity,
and τ sets how far apart the effort levels behave.

[LIT-877](../literature.d/LIT-877.md) introduced this recipe and gives the reason for the
exponential in Appendix C. Suppose the gain in solve probability from one
more token of reasoning decays exponentially with length. Then the length
that best trades accuracy against the penalty rises *linearly* with b, at a
slope s/τ. The authors call this a local approximation, not a prediction
that measured lengths will be linear.

## What was measured

**The knob's response, on one checkpoint.** [LIT-877](../literature.d/LIT-877.md) sweeps effort from
25 to 100 (Figures 9 and 12). The average over eight reasoning benchmarks
rises from 67.1 to 76.3, DeepSWE v1.1 from 66.0 to 74.2, and
Terminal-Bench 2.1 from 82.4 to 90.6, for about 2.5× the output tokens.
Per benchmark, length grows 2.0–3.1×, and no reasoning benchmark loses
accuracy as effort rises. MathArena Apex goes from 25.3 to 65.6. The gains
are front-loaded: effort 60–80 recovers most of the maximum's accuracy at
under half its tokens. The last step to 100 lengthens agent trajectories
1.6–1.8× for small gains. The paper says effort values between the trained
levels give interpolated behaviour. It does not list the trained levels, so
the sweep cannot be checked against that claim.

**Weaker in agent scaffolds than in the main text.** Appendix B.2 runs the
same sweep in three coding scaffolds. Length grows monotonically with effort
in every one, but accuracy "tracks this growth only loosely", with
"plateaus and dips at intermediate settings in most panels". Figure 11's
caption says effort "correlates only weakly with accuracy across coding
scaffolds". §5.3.3 calls the improvement monotonic, which is true of the
reasoning benchmarks and not of these.

## Conditions

- **RL with group-relative advantages.** The subgrouping assumes a
  GRPO-style estimator with several samples per prompt. Under a learned
  value function the recipe would need restating
- **The training levels and τ are not reported.** The set of effort levels
  used in training, k₀, τ, C_max and L_norm are not given. Only the API
  mapping (low 50, high 75, max 100) is
- **The cap matters.** Once a response hits C_max the marginal penalty is
  zero, and Appendix C's argument no longer applies

## What this does not say

**It does not say this beats a hard budget.** No comparison is run against
truncating at a token limit, against separate checkpoints per penalty, or
against a linear or step schedule for k(b). The exponential is motivated,
not tested against its alternatives.

**It does not say high effort is worth it.** The paper's own reading is
the opposite: the maximum tier is "best reserved for the most challenging
tasks".

## Known implementations

- DeepSeek-V4.1-Flash: API tiers low, high and max map to b = 50, 75, 100
