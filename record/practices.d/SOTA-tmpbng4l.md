---
status: Proposed
promote_when: >-
  A group other than these two comparing, at matched total inference cost
  with the checker's own cost counted, many independent samples filtered by
  a checker the system would actually have (a proof checker, tests the
  model can see or writes itself) against the obvious alternatives for the
  same budget: one or a few samples from a larger model, or longer
  generation per sample. It reports the success rate under that checker,
  not coverage under the benchmark's hidden grader, on more than one task
  and with more than one run or problem draw. What would not satisfy it:
  another coverage curve under a benchmark's grading tests, which shows that
  a correct sample exists and nothing about whether a deployed system finds
  it; or a gain from sampling more measured against a single-attempt system
  at a different number of submissions.
consensus: emerging
consensus_note: >-
  That success under a real checker keeps rising with the number of samples
  is reported by two groups with no authors in common, two years apart, on
  different tasks: LIT-650 on competitive programming with filtering on the
  problem's example tests, LIT-tmp3tk47 on Lean proofs and, with the
  benchmark's grader as an upper bound, on code and SWE-bench. LIT-388 made
  the same observation about pass@k in 2021, but only under hidden tests.
  What neither group settles is whether this is the best use of the
  compute: AlphaCode concluded model quality is the lever, and
  LIT-tmp3tk47's FLOP-matched comparison favours the smaller model on three
  tasks and the larger on one. Not assessed beyond these.
title: 'Where a checker the deployed system has can judge each answer, draw many independent samples and keep one that passes, and set the budget from the coverage curve'
version: 1
tags:
- inference-optimization
- analysis-and-evaluation
- agents-and-environments
date: '2026-12-10'
source:
# LIT-tmp3tk47 (Large Language Monkeys) is the systematic measurement:
# coverage against samples up to 10,000 on five tasks and thirteen models,
# the one deployable checker (Lean), and the comparison with majority vote
# and a reward model on shared sample pools that bounds this practice's
# scope. LIT-650 (AlphaCode) is the independent earlier evidence with a
# selector a deployed system has: the solve rate within ten submissions,
# after filtering on the example tests, rises log-linearly with samples.
- LIT-tmp3tk47
- LIT-650
introduced_by:
# AlphaCode (2022) is the first work in the record to state the instruction
# as a method: sample very large numbers of programs, filter on the tests
# the problem gives, submit few. LIT-tmp3tk47 (2024) generalises the
# measurement and names coverage and precision, but does not originate the
# instruction.
- LIT-650
compared_against:
- SOTA-280
implementations:
- 'AlphaCode'
summary: >-
  Brown et al. (2024), [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md), and Li et al. (2022), [LIT-650](../literature.d/LIT-650.md). Coverage,
  the share of problems with at least one correct sample, rises smoothly
  with the number of samples up to 10,000, and where an exact checker
  picks the correct sample it is the success rate. Without one it is only
  an upper bound: on MATH (Llama-3-8B) coverage reaches 98.44% while
  majority vote and a reward model stop near 41% from about 100 samples.
  The code and SWE-bench headlines use the benchmark's grader as the
  checker. One sample pool per configuration; the checker's cost is not
  counted.
---

<!-- inactive-ok-file: SOTA-459, SOTA-tmp5617a, SOTA-tmp9xha2 — Deferred; named only as a neighbour whose small-N condition the reward-model result bears on, not for its claim -->
<!-- inactive-ok-file: SOTA-284 — Proposed; named only as the practice whose sense of "coverage" differs from this one's -->

# SOTA-tmpbng4l: Where a checker the deployed system has can judge each answer, draw many independent samples and keep one that passes, and set the budget from the coverage curve

## What to do

When every candidate answer can be checked automatically **by something the
deployed system actually has** — a proof checker, a type checker, unit tests
the model is allowed to run, a simulator that scores the output — spend
inference compute on repeated sampling:

1. Draw many independent samples from the same prompt at a moderate
   temperature. No feedback between attempts is needed.
2. Run each through the checker and return one that passes.
3. Before fixing a budget, measure **coverage against the number of
   samples** `k` on a held-out set of your own problems, with the unbiased
   pass@k estimator over one pool of `N ≥ k` samples per problem. Under an
   exact checker that curve *is* the success rate at each budget, so it is
   the curve to set the budget from. Where you are choosing a model size,
   draw it for each candidate on a FLOP or dollar axis rather than on `k`.

If no such checker exists, this practice does not apply, and the coverage
curve is an upper bound on what any selector will recover. See the
conditions.

## Why

**Coverage keeps rising long after one sample stops being informative.**
[LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) drew 10,000 independent samples per problem (250 on SWE-bench
Lite) on five tasks, for Llama-3 8B and 70B, Gemma, all eight Pythia models
and DeepSeek-Coder-V2, and found coverage rising smoothly with `k` on every
task (Figures 2 and 3). Gemma-2B on CodeContests goes from 0.02% at one
sample to 7.1% at 10,000; Pythia-160M on MATH from 0.27% to 57%. On Lean
proofs, the one task whose checker a deployed system would have, Llama-3-8B-
Instruct with repeated sampling passes GPT-4o's single-attempt score; from
the plot its MiniF2F-MATH coverage reaches about 0.48 (read off Figure 4 by
the record, approximately). The only failure of the pattern is Pythia on
CodeContests, at zero for all eight sizes at 10,000 samples: a model that
never produces a correct program gains nothing from producing more of them.

**With a checker that is exact, coverage is success.** That is the whole
argument for the instruction, and the paper's own: "in these cases,
precision is handled automatically, and improving coverage directly
translates into higher success rates" (§2). It holds for Lean. For the two
code tasks it holds in the paper only because the checker was the
benchmark's hidden grading tests, which is the subject of the first
condition below.

**Independent evidence with a selector a deployed system has.**
[LIT-650](../literature.d/LIT-650.md) (AlphaCode, 2022) sampled up to a million programs per
competitive-programming problem, filtered them on the example tests the
problem statement gives, clustered the survivors and submitted at most ten.
Its `10@k`, the solve rate within ten submissions, rose approximately
log-linearly with `k`, bending down at the highest budgets, and reached
34.2% on held-out CodeContests problems. That is a real selector rather than
an oracle, and it is the earlier and the stronger evidence that the
instruction survives contact with deployment, from a group with no authors
in common with [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md).

**The checker is what makes the samples pay: without one, selection stops
at about 100.** [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md)'s §4.1 is the comparison that bounds this
practice. On 128-problem subsets of GSM8K and MATH, on the same pool of
10,000 samples, it ran [SOTA-280](SOTA-280.md)'s majority vote, best-of-N under the
ArmoRM-Llama3-8B reward model and a reward-weighted vote, each averaged over
100 random subsets per `k`, against coverage under the reference answer. All
three selectors stop improving at about 100 samples. On MATH with
Llama-3-8B-Instruct, coverage goes from 82.9% at 100 samples to 98.44% at
10,000, and the best selector moves from 40.50% to 41.41% over the same
range. Figure 8 shows why for the vote: the problems coverage gains late are
those where the correct answer is a small share of samples, which is exactly
the case a vote cannot pick. So the gain this practice recommends is the gap
between coverage and those selectors, and it exists only where the checker
replaces them.

## Conditions

**"Automatically checkable" in a benchmark usually means the grader, not
something you have.** The paper's CodeContests checker is "the concatenation
of public, private, and generated tests", and its SWE-bench checker is the
repository's test suite used for grading; the model sees neither. Its
headline, 15.9% at one sample to 56% at 250 on SWE-bench Lite against 43%
for the best single-submission system, is pass@250 under the grader against
a system that submitted once, and the five-sample cost comparison in its
Table 1 is pass@5 under the same grader. Those are upper bounds, of the kind
[SOTA-210](SOTA-210.md) says pass@k always is. A checker counts for this practice
only if the deployed system can run it.

**Tests are an imperfect checker.** [LIT-650](../literature.d/LIT-650.md) found filtering on the example
tests removed about 99% of samples and left about 10% of problems with no
surviving sample, and hand-checked HumanEval solutions passing every test
at a 30% false-positive rate. [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) found 34 of 300 SWE-bench Lite
issues with flaky tests (30 flaky on the gold patch) and a reference
solution failing its own tests on 35 of 122 CodeContests problems with
Python solutions. A checker that passes wrong answers turns more samples
into more false positives; run it on known-correct solutions before trusting
it as the selector. [SOTA-tmp5617a](SOTA-tmp5617a.md) states that audit as a practice of its own, for any grader, with the hand-check that step cannot replace.

**Without an exact checker, do not scale a vote or a learned scorer far
past about 100 samples.** That is the §4.1 result above: two models, two
math datasets, one reward model, one sample pool each. In all four panels of
Figure 7, best-of-N under the reward model also peaks between about 10 and
100 samples and ends lower at 10,000 (MATH, 8B: about 0.35 to about 0.31,
read off the plot by the record; the text calls it a plateau). That is the
overoptimization shape [LIT-795](../literature.d/LIT-795.md) measured, and it is the case [SOTA-459](SOTA-459.md)'s
small-N condition is about. No trained verifier or process reward model was
tested, so whether a better scorer moves the plateau is open.

**Whether samples are the best use of the compute depends on the task.**
At matched inference FLOPs, Llama-3-8B-Instruct with more samples beats 70B
with fewer on MiniF2F, GSM8K and MATH coverage, and 70B is "almost always"
better on CodeContests (Figure 4). Two sizes of one family; FLOPs from a
formula; the checker's cost not counted; coverage under the grader on three
of the four tasks. [LIT-650](../literature.d/LIT-650.md) reached the opposite emphasis on its task:
larger models have steeper solve-rate curves, so model quality is the lever
against the exponential growth in samples. That is why step 3 says to draw
the curve per candidate on your own task rather than assume an allocation.

**The power law is a description, not a forecast.** An exponentiated power
law, `c ≈ exp(a·k^b)`, fits most coverage curves in-sample (§3.1), poorly on
MiniF2F by the authors' account, and no fit is tested on samples beyond its
data. Measure the curve to the budget you will use; do not extrapolate it.

**Cost grows linearly in samples and the solve rate roughly with its
logarithm.** Both papers show this shape. Each doubling of the budget buys a
similar increment, so the curve, not the existence of a gain, is what
decides the budget.

**Single pools, small subsets, short generations.** One pool of samples per
model and task; 128 to 300 problems per task; generations of 200 to 1,024
tokens with few-shot prompts; the SWE-bench temperature tuned on 50 test
problems. On answer-only tasks at 10,000 samples some coverage may be
guessing; validity of correct chains was hand-checked only on GSM8K for one
model (96 of 105 valid).

**"Coverage" here is an empirical rate,** the share of benchmark problems
with any correct sample. [SOTA-284](SOTA-284.md) uses the word for a property of one
model's distribution; the two are related and not the same.

Where the selector is a learned reward model and inference must cost one sample, [SOTA-tmp9xha2](SOTA-tmp9xha2.md) (BOND, `Deferred`) distils the best-of-N choice into the policy instead; it gives up the checker's guarantee this practice relies on.

## Source

Brown et al. (2024), [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) — [ARXIV-2407.21787](https://arxiv.org/abs/2407.21787), read as [NOTE-tmpepyd0](../notes.d/NOTE-tmpepyd0.md).
Li et al. (2022), [LIT-650](../literature.d/LIT-650.md) — [ARXIV-2203.07814](https://arxiv.org/abs/2203.07814).

## Known implementations

- AlphaCode samples and filters at this scale ([LIT-650](../literature.d/LIT-650.md)). Adoption, not
  evidence.
