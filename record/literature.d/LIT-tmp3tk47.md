---
status: Active
title: 'Large Language Monkeys: Scaling Inference Compute with Repeated Sampling'
version: 1
tags:
- inference-optimization
- analysis-and-evaluation
- agents-and-environments
date: '2026-12-09'
published: '2024-07-31'
arxiv: '2407.21787'
first_author: 'Brown'
keywords:
- 'repeated-sampling'
- 'inference-compute'
- 'test-time-compute'
- 'coverage'
- 'pass-at-k'
- 'verifiers'
- 'majority-voting'
- 'best-of-n'
- 'reward-models'
- 'inference-scaling-laws'
- 'swe-bench'
- 'formal-proofs'
implementations: []
compared_against:
- LIT-468
summary: >-
  Brown et al. (2024), [ARXIV-2407.21787](https://arxiv.org/abs/2407.21787). Draw up to 10,000 independent
  samples per problem (250 on SWE-bench Lite) and measure coverage, the
  fraction of problems with at least one correct sample. Coverage rises
  smoothly with the number of samples on five tasks, for thirteen models
  from 70M to 70B and DeepSeek-Coder-V2 on SWE-bench, and a
  two-parameter curve fits it in-sample.
  Coverage is pass@k with a perfect selector. On code the selector was the
  grading tests, so SWE-bench Lite's 15.9% → 56% at 250 samples is an upper
  bound, set against single-submission systems at 43%. Where selection has
  to be real, on 128-problem subsets of GSM8K and MATH, majority voting and
  reward-model selection stop at around 100 samples. On MATH with
  Llama-3-8B-Instruct the selected answer ends near 41% while coverage
  reaches 98.44%. One pool of samples per configuration.
---
<!-- inactive-ok-file: SOTA-284, SOTA-tmp5617a, SOTA-tmpbng4l — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp3tk47: Large Language Monkeys: Scaling Inference Compute with Repeated Sampling

Brown, Juravsky, Ehrlich, Clark, Le, Ré and Mirhoseini (2024), Stanford,
Oxford and Google DeepMind. [ARXIV-2407.21787](https://arxiv.org/abs/2407.21787), submitted 31 July 2024;
read at v3 (30 December 2024). Samples and code are released.

## Key takeaways

- **Two quantities, and the paper measures mostly one** (§1, §2).
  *Coverage* is the fraction of problems for which any sample is correct.
  *Precision* is whether the correct sample can be picked out. Coverage is
  computed as pass@k with the unbiased estimator of [LIT-388](LIT-388.md), from one pool
  of N samples per problem
- **The tasks and their selectors** (§2, Appendix A, B): 128 random test
  problems each from GSM8K and MATH, judged by the reference answer; 130
  MiniF2F-MATH problems in Lean 4, judged by the proof checker; 140
  CodeContests problems, judged by "the concatenation of public, private,
  and generated tests"; SWE-bench Lite's 300 issues, judged by the
  repository's test suite. Only the Lean checker is a selector that a
  deployed system has. The other four are the benchmark's own grader
- **Coverage scales with samples** (Figures 2 and 3): Gemma-2B on
  CodeContests from 0.02% to 7.1%, Pythia-160M on MATH from 0.27% to 57%.
  DeepSeek-Coder-V2-Instruct with Moatless Tools on SWE-bench Lite goes
  from 15.9% at one sample to 56% at 250. That 56% is compared with
  43% for the best single-submission system. Every Pythia model scores
  zero on CodeContests at 10,000 samples
- **An exponentiated power law, c ≈ exp(a·k^b), fits most curves** (§3.1,
  Figure 5, Appendix C). It is fitted by least squares to 40 log-spaced
  points of the same curve it is scored on. No fit is used to predict
  beyond its data. The exponent ranges from b = −0.08 (MiniF2F, a poor
  fit by the authors' account) to −0.9 (GSM8K)
- **Within a model family the curves have one shape** (§3.2, Figure 6).
  Shifted along log k, Llama-3, Gemma and Pythia curves overlay. This is
  shown by overlay only, with no quantity
- **At equal inference FLOPs the better allocation depends on the task**
  (§2.3, Figure 4): Llama-3-8B-Instruct with more samples beats 70B with
  fewer on MiniF2F, GSM8K and MATH coverage, and 70B is "almost always"
  better on CodeContests. FLOPs are computed from a formula. Two sizes,
  one family, and the verifier's cost is not counted
- **The cost table assumes the oracle** (Table 1): five DeepSeek samples,
  29.62% at $10.8 for the 300 issues, against one GPT-4o attempt (24.00%,
  $39) and one Claude 3.5 Sonnet attempt (26.70%, $51). The DeepSeek
  figure is pass@5 under the hidden tests. Figure 9 gives the single-attempt
  rates as 24.67% and 26.67%
- **Selection without a checker stops early** (§4.1, Figure 7). Majority
  vote, best-of-N under the ArmoRM-Llama3-8B reward model, and
  reward-weighted vote on GSM8K and MATH, with Llama-3-8B- and
  70B-Instruct, each estimated over 100 random subsets per k. All three
  stop improving at about 100 samples. On MATH with the 8B model, coverage
  goes from 82.9% at 100 samples to 98.44% at 10,000. Over the same range
  the best selector moves from 40.50% to 41.41%
- **Best-of-N under the reward model declines, which the text does not
  say.** In all four panels of Figure 7 it peaks between about 10 and 100
  samples and finishes lower at 10,000 (MATH, 8B: about 0.35 to about
  0.31). The text calls this a plateau. The values were read off the
  figure by this record
- **The correct chains are mostly sound** (Table 2): 105 hand-graded
  correct GSM8K chains from Llama-3-8B-Instruct, 96 valid, 6 invalid, and
  3 on a problem whose reference answer is wrong (Appendix E). The check
  covers GSM8K and one model only
- **Two benchmark defects** (§4.2, Appendix B). 34 of 300 SWE-bench Lite
  issues have flaky tests, 30 of them flaky even on the gold patch.
  Removing them leaves 54.14% against 41.35% (Figure 9). On 35 of 122
  CodeContests problems with Python solutions, a reference solution fails
  the problem's own tests

## Standing in the anthology

**Filed as the record's first paper about spending inference compute by
sampling more, and read mainly for its bound.** [LIT-650](LIT-650.md) says the record
had "no test-time-compute cluster", and that was still true until this
filing. This note is a start on one, not a cluster.

**The sentence that travels is measured against the wrong baseline**
([DP-010](../../docs/design-principles.md#dp-10)). The abstract's "56% with 250 samples, outperforming the
single-sample state-of-the-art of 43%" compares pass@250 with the
grading tests as selector against a system that submitted one patch per
issue. The abstract's next clause, "where answers can be automatically
verified, these increases in coverage directly translate into improved
performance", holds for the Lean proofs. For CodeContests and SWE-bench
the "verifier" was the benchmark's hidden grader, which a deployed system
does not have. [LIT-650](LIT-650.md)'s `n@k` names the distinction, and [SOTA-210](../practices.d/SOTA-210.md) already
says pass@k is an upper bound. This paper's headline is an instance of
that bound, reported as a result.

**The load-bearing finding is §4, and it is under-reported in one
detail.** Coverage and selected accuracy diverge by more than 50 points on
MATH, and the gap grows with the number of samples. That is the paper's
best-evidenced result: four panels, one pool of 10,000 samples per
problem, 100 resamples per point. Figure 7 also shows reward-model
best-of-N falling past its peak. That is the overoptimization shape [LIT-795](LIT-795.md)
measured, seen here with a fixed generator and an off-the-shelf reward
model. The text never mentions it.

**Its measurement of self-consistency at scale is the reason for the
`compared_against`.** Figure 7 runs [LIT-468](LIT-468.md)'s majority vote to 10,000
samples, beside a reward model and against coverage. Wang et al. advised
five or ten paths. Here the vote keeps improving to about 100 samples and
then stops, and on MATH it stops far below what the pile
contains. Figure 8 shows why. On many problems the correct answer is a
small fraction of samples, and the vote returns the commoner wrong one.

**What it does not move.** The FLOP comparison is the second measurement
[LIT-650](LIT-650.md) asked for before filing a model-size-versus-samples practice, and
it is not quite the one asked for. It trades model size against samples
at inference, not training compute against sampling. It scores coverage
under oracle verifiers on three of four tasks, not `n@k`. And it finds
the smaller model wins on three tasks and loses on competitive
programming, which is AlphaCode's task. It is evidence that the answer
depends on the task, not that either allocation is right.

The word *coverage* means different things here and in [LIT-474](LIT-474.md). There it
is the mass a model puts on good responses, a property of one
distribution. Here it is the empirical rate at which a benchmark's
problems get any correct sample. [SOTA-284](../practices.d/SOTA-284.md) rests on the first. What this
paper adds to it is a second instance of that practice's condition that
a learned scorer, not an exact verifier, stops best-of-N from scaling.

[SOTA-tmpbng4l](../practices.d/SOTA-tmpbng4l.md) takes from it the coverage curves to 10,000 samples, the Lean result where coverage is success, and the §4.1 comparison that confines the practice to tasks with a deployable checker: on MATH, 98.44% coverage against 41.41% selected.

[SOTA-tmp5617a](../practices.d/SOTA-tmp5617a.md) takes from §4.2 and Appendix B the 34 flaky SWE-bench Lite issues and the 35 of 122 CodeContests problems whose reference solution fails its own tests, and from Figure 9 the one comparison showing that removing the flaky issues left the conclusion unchanged.
