---
number: 478
status: Read
formerly:
- NOTE-tmpepyd0
paper: LIT-890
title: 'Large Language Monkeys: Scaling Inference Compute with Repeated Sampling'
version: 1
date: '2026-12-09'
summary: >-
  Up to 10,000 independent samples per problem on five tasks and models
  from 70M to 70B. Coverage (pass@k under the benchmark's own grader) rises
  smoothly, and an exponentiated power law fits it in-sample. Only Lean
  proofs have a selector a deployed system would have. On GSM8K and MATH,
  majority vote and reward-model selection stop at about 100 samples, and
  reward-model best-of-N declines after its peak. On MATH (8B) coverage
  reaches 98.44% and the best selector 41.41%. One sample pool per
  configuration, 128 to 300 problems per task. Read in full at arXiv v3,
  appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-284, SOTA-353, SOTA-411, SOTA-459 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-478: Large Language Monkeys: Scaling Inference Compute with Repeated Sampling

Read in full from the arXiv v3 PDF (30 December 2024) as extracted text:
seven sections, references and Appendices A to E. Figures 4 and 7 were
also rendered and inspected. The values quoted from them here are read
off the plots, approximately. Figures 2, 3, 5, 6, 8, 9 and 10 were read
from the labels that survived extraction, and Figure 8 from a
low-resolution render. v1 (31 July 2024) and v2 were not compared
with v3.

## Contribution

A systematic measurement of how far drawing more independent samples
raises the share of problems a model can solve. It spans five tasks,
three model families and 70M to 70B parameters, up to 10,000 samples per
problem. AlphaCode had shown this for one system on competitive
programming. The paper separates the two things repeated sampling needs:
*coverage*, that a correct sample exists, and *precision*, that it can be
found. It then shows that on math word problems the standard selectors
recover little of the coverage beyond about 100 samples.

## Key insight

**Repeated sampling is only as good as the selector, and the selector,
not the model, sets the ceiling.** Coverage keeps rising because more
problems get one rare correct sample. A rare correct sample is exactly
what a majority vote cannot pick, and what a learned reward model fails
to pick more often as the pile grows. With a checker that is exact, as in
Lean, coverage is success. Without one, coverage is an upper bound, and
the gap between it and what you can select grows with the number of
samples.

## Assumptions

- **Independent samples**, one prompt, fixed temperature. No feedback
  between attempts, no multi-turn refinement on CodeContests or MiniF2F
  (§5)
- **Short generations**: 200 tokens for Lean, 512 for GSM8K and MATH,
  1,024 for CodeContests. Few-shot prompts (5 examples for Lean, GSM8K
  and MATH, 2 for CodeContests). Temperature 0.5 (Lean), 0.6 (others;
  top-p 0.95 on CodeContests), 1.6 on SWE-bench Lite (Appendix A, B.1)
- **The SWE-bench temperature was chosen on test problems**: a sweep over
  1.0, 1.4, 1.6 and 1.8 "on a random subset of 50 problems from the test
  set" (B.1)
- **Selectors**: Lean 4 proof checker (lean-dojo, 10 s per tactic);
  CodeContests public, private and generated tests together; the
  SWE-bench harness, with flaky suites run 11 times and majority-voted;
  for GSM8K and MATH, exact match or `is_equiv` against the reference
  answer
- **Subsets**: 128 random test problems for GSM8K and MATH, 130 for
  MiniF2F-MATH, 140 for CodeContests (no image tags), 300 for SWE-bench
  Lite
- **One pool of samples per model and task.** Variance across problem
  draws, seeds or prompts is not reported. The unbiased pass@k estimator
  is low-variance per problem, but a 128-problem subset still carries
  about ±4 points of sampling error at 40% (this record's arithmetic)
- **FLOPs** from 2·(params + 2·layers·d·context) per token, summed over
  prompt and completions (§2.3). Dense Llama-3 only. Verification is not
  costed
- **Reward model**: ArmoRM-Llama3-8B-v0.1, an outcome reward model chosen
  for its RewardBench reasoning score. Not trained on these generations.
  No process reward model and no trained verifier is tested

## Key results

- **Coverage grows with samples on every task** (Figure 2, §2.1). For
  Llama-3-8B- and 70B-Instruct at 10,000 samples and for
  DeepSeek-Coder-V2-Instruct at 250, each weaker model passes GPT-4o's
  single-attempt score. SWE-bench Lite: 15.9% at one sample, 56% at 250,
  against 43% for CodeStory Aide (GPT-4o and Claude 3.5 Sonnet, one
  submission)
- **Across sizes and families** (Figure 3, §2.2): Gemma-2B on
  CodeContests from 0.02% to 7.1%; Pythia-160M on MATH from 0.27% to 57%.
  All eight Pythia models stay at zero on CodeContests at 10,000 samples
- **Power-law fit** (Figure 5, Figure 10, Appendix C): log c ≈ a·k^b, fit
  with SciPy `curve_fit` on 40 log-spaced points. In-sample mean
  absolute errors range from 0.002 (Llama-3-8B-Instruct, CodeContests) to
  0.0297 (Llama-3-8B-Instruct, MiniF2F). The fitted b is −0.11 on
  CodeContests for both Llama sizes, −0.43 and −0.46 on MATH, and −0.87
  and −0.9 on GSM8K
- **Same shape within a family** (Figure 6, §3.2): shifting each curve
  left in log k so all pass through (1, c) makes them overlay. "The
  multiplicative increase in the sample budget needed to improve coverage
  from c to c′ is approximately constant" within a family. Shown only by
  overlay
- **FLOP-matched sizes** (Figure 4): 8B beats 70B at every FLOP budget on
  MiniF2F, GSM8K and MATH coverage, and 70B is "almost always" better on
  CodeContests. From the plot, MiniF2F coverage reaches about 0.48 for 8B
  by 10^16 FLOPs and about 0.52 for 70B by 10^17. On MATH the two curves
  meet near 0.95
- **API cost** (Table 1): DeepSeek ×5 at 29.62% for $10.8 against GPT-4o
  at 24.00% for $39 and Claude 3.5 Sonnet at 26.70% for $51, all with
  Moatless Tools. Figure 9 gives 24.67% and 26.67% for the two single
  attempts
- **Selectors** (Figure 7, §4.1; read from the plot except where quoted):

  | | pass@1 | majority vote, plateau | RM best-of-N, peak → 10⁴ | coverage at 10⁴ |
  |---|---|---|---|---|
  | GSM8K, 8B | ≈0.77 | ≈0.88 | ≈0.86 → 0.84 | ≈1.0 |
  | GSM8K, 70B | ≈0.93 | ≈0.97 | ≈0.95 → 0.91 | ≈1.0 |
  | MATH, 8B | ≈0.27 | 41.41% (text) | ≈0.35 → 0.31 | 98.44% (text) |
  | MATH, 70B | ≈0.47 | ≈0.58 | ≈0.53 → 0.50 | ≈0.98 |

  Reward-weighted majority vote tracks plain majority vote in all four
  panels
- **Rare correct answers** (Figure 8): sorted by the fraction of 10,000
  samples that are correct, many MATH problems have a correct answer in a
  small fraction of samples, and majority vote misses most of those
- **Chain-of-thought validity** (Table 2): of 105 correct GSM8K chains
  from Llama-3-8B-Instruct, 96 valid, 6 invalid, 3 on a mislabelled
  problem. In the hardest bin (pass@1 0–10%, 5 problems), 11 of 15 valid
- **Benchmark defects** (§4.2, Appendix B): 34 flaky SWE-bench Lite
  problems (11.3%), 30 flaky on the gold patch, one more flaky by machine.
  Without them, 54.14% against 41.35% (Figure 9). In CodeContests, 35 of
  the 122 test problems with Python solutions have a reference solution
  that fails the problem's own tests. One GSM8K reference answer is wrong
  (Appendix E)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Coverage rises with the number of samples, across tasks, sizes and families | strong | Figures 2, 3: five tasks, thirteen models plus DeepSeek-Coder-V2, up to 10⁴ samples. Exception: Pythia at zero on CodeContests |
| C2 | Where answers can be checked automatically, coverage "directly translates" into performance | strong for Lean, unsupported for CodeContests and SWE-bench as a deployable claim | The code selectors are the benchmark's hidden tests (A.2, §2). The paper says the tests are hidden from the model (§2, §4.2.2) and still counts them as the selector |
| C3 | Repeated sampling of DeepSeek-Coder-V2 beats the single-sample SOTA on SWE-bench Lite, 56% against 43% | weak as a comparison | pass@250 under the grader against a one-submission system. The number is real; the comparison is not like for like. Temperature tuned on 50 test problems |
| C4 | Coverage follows an exponentiated power law, "suggesting" inference scaling laws | weak | In-sample fits of a two-parameter curve to smooth monotone curves. No held-out k, no extrapolation test. Poor on MiniF2F by the authors' account |
| C5 | Within a family, coverage curves share a shape and differ by a shift in log k | weak | Figure 6 overlay, no fitted quantity |
| C6 | Smaller model with more samples can beat a larger model at equal FLOPs, depending on task | moderate | Figure 4: two sizes, one family, four tasks, coverage under oracle selectors, verifier cost not counted |
| C7 | Five samples of DeepSeek beat one of GPT-4o or Claude at under a third of the price | weak | Table 1: pass@5 under the hidden tests against pass@1. The cost of running tests and the selection problem are excluded |
| C8 | Majority vote and reward-model selection plateau at about 100 samples, far below coverage | strong | Figure 7: two models, two datasets, 10⁴ samples, 100 subsets per k. One reward model |
| C9 | Selection "plateaus beyond several hundred samples" | contradicted by the body | The abstract's wording. The introduction says "approximately 100", §4.1 "around 100", and the Figure 7 caption "before reaching 100 samples" |
| C10 | There is signal for a verifier to exploit: correct chains are mostly valid | moderate | Table 2: 105 chains, GSM8K, one model. Not checked on MATH or on small models |
| C11 | Flaky tests do not change the SWE-bench conclusion | moderate | Figure 9: 54.14% against 41.35% on 266 problems |

## Method

For each problem, draw N independent samples at a fixed temperature
(N = 10,000; 250 on SWE-bench, each one a full Moatless Tools
trajectory). Count the correct ones, C_i, with the task's checker. Report
pass@k for every k ≤ N with the unbiased estimator
1 − C(N − C_i, k)/C(N, k), averaged over problems. For the selectors,
draw 100 random subsets of size k from the 10,000, apply majority vote,
reward-model argmax or reward-summed vote, and report the mean and
standard deviation.

## Concepts

- **Coverage** — the fraction of problems for which at least one of k
  samples is correct under the task's checker. Equal to pass@k. Not the
  *coverage profile* of [LIT-474](../literature.d/LIT-474.md), which is a property of one model's
  distribution
- **Precision** — how often the correct samples can be identified among
  those generated. Measured only for GSM8K and MATH
- **Oracle verifier** — the paper's name for judging GSM8K and MATH
  samples against the reference answer. CodeContests and SWE-bench are
  judged the same way in effect, against the benchmark's grading tests,
  and are not called oracle
- **Repeated sampling** — independent samples, same prompt, no
  interaction between attempts

## Connections

The metric and its estimator are [LIT-388](../literature.d/LIT-388.md)'s pass@k. The precedent is
AlphaCode ([LIT-650](../literature.d/LIT-650.md)): performance still rising at a million samples, and
`n@k` as the bounded version of pass@k. That paper also built
CodeContests. Majority vote is self-consistency ([LIT-468](../literature.d/LIT-468.md)). Verifier-ranked
best-of-N is [LIT-389](../literature.d/LIT-389.md), which also built GSM8K. MATH is [LIT-411](../literature.d/LIT-411.md). The
models include Llama 3 ([LIT-179](../literature.d/LIT-179.md)), Gemma ([LIT-871](../literature.d/LIT-871.md)) and a
DeepSeek-Coder model the paper cites through DeepSeek-V2 ([LIT-174](../literature.d/LIT-174.md)).
Pythia, SWE-bench, MiniF2F, ArmoRM and the shared-prefix kernels (§5;
Hydragen is by the same authors) are not in the record. The training
scaling laws it takes its framing from are [LIT-028](../literature.d/LIT-028.md) and [LIT-068](../literature.d/LIT-068.md). [LIT-795](../literature.d/LIT-795.md)
measured the shape seen in the reward-model curve here: proxy-scored
best-of-N rising and then falling as N grows.

## Recommendations

- **R1** — When reporting a gain from sampling more, report the success
  rate under the selector you would deploy, beside coverage. Compare
  against baselines at the same number of submissions. *Topic:*
  analysis-and-evaluation. *Status:* standard. *Strength:* strong for the
  size of the gap (C8). *Applies when:* the task has no exact checker
  that a deployed system would have
- **R2** — Without an exact checker, do not scale majority voting or
  reward-model best-of-N far past about 100 samples, and expect best-of-N
  under a fixed reward model to get worse past its peak. *Topic:*
  inference-optimization. *Status:* experimental. *Strength:* moderate
  (C8; two models, one reward model, two math datasets)
- **R3** — Where an exact checker exists, as with Lean, sample widely,
  and measure the coverage-per-FLOP curve of each candidate model size on
  your task before choosing between a large model and many samples from a
  small one. *Topic:* inference-optimization. *Status:* experimental.
  *Strength:* weak (C6)
- **R4** — Before using a test suite as a selector, run it repeatedly on
  the reference solutions to find flaky and over-specific tests.
  *Strength:* the defects are measured (§4.2). Whether auditing changes
  outcomes is not measured; Figure 9 suggests little at the aggregate

## Bearing on the record

**Nothing in the record is about test-time compute allocation yet.**
There is no paper on compute-optimal test-time scaling, and no practice
on how to divide inference compute between sampling, search and model
size. [LIT-650](../literature.d/LIT-650.md) recorded the gap in words ("no test-time-compute cluster").
The nearest neighbours are about other mechanisms: recurrent depth
([LIT-683](../literature.d/LIT-683.md), [SOTA-411](../practices.d/SOTA-411.md)), parallel test-time scaling inside a model report
([LIT-128](../literature.d/LIT-128.md)) and test-time training ([SOTA-235](../practices.d/SOTA-235.md)). What the record does hold is
the verifier side of the question, and that is where this paper bears.

**[SOTA-210](../practices.d/SOTA-210.md) — evidence for its upper-bound section, and a worked
instance of it.** Its section "What pass@k is an upper bound on" rests
on [LIT-650](../literature.d/LIT-650.md)'s statement that pass@k = k@k. This paper shows the bound's
size where selection is real: on MATH, 98.44% coverage against 41.41%
selected. It also reports its own headline in the unbounded metric: pass@250
on SWE-bench against a one-submission SOTA. It does not touch the
practice's main finding about RL, which compares base and tuned models on
the same metric.

**[SOTA-280](../practices.d/SOTA-280.md) — evidence that bounds it, not a contradiction.** The practice
says "start at five or ten paths" and its conditions say five or ten "is
a rule of thumb without a scaling story". This paper supplies one for two
models on GSM8K and MATH. The vote keeps improving to about 100 samples,
then stops, well short of coverage. Its account of why the method works
("wrong answers tend to be reached idiosyncratically") holds where the
model is right more often than any one wrong answer. Figure 8 is the
other case: problems where the correct answer is rare and the vote
returns a commoner wrong one, however many paths are drawn. This also
partly answers [NOTE-217](NOTE-217.md)'s open question whether a weighted vote would do
better. Weighting by an outcome reward model did not (C8), and weighting
by likelihood was not tested.

**[SOTA-284](../practices.d/SOTA-284.md) and [SOTA-459](../practices.d/SOTA-459.md) — a second instance of their verifier
condition.** [SOTA-284](../practices.d/SOTA-284.md) notes that with a learned scorer, [LIT-795](../literature.d/LIT-795.md) found
best-of-N quality peaks and falls as N grows. [SOTA-459](../practices.d/SOTA-459.md) advises small N
while the critic is weak. Figure 7 shows the same peak-and-decline with
an off-the-shelf 8B reward model and a fixed generator, in all four
panels, and the text does not mention it. It is evidence for both
conditions, from a different setting than [LIT-795](../literature.d/LIT-795.md)'s synthetic gold
labels.

**[LIT-650](../literature.d/LIT-650.md) — partly the second measurement it asked for.** AlphaCode's
note records the model-size-against-samples allocation as a candidate
practice that "would promote with a second measurement of the
training-versus-sampling trade-off on a different task". Figure 4 is a
FLOP-matched size-against-samples comparison on four tasks. But it trades
inference compute, not training compute. It scores coverage under the
grader. And it finds the answer flips with the task: 8B wins on three,
70B on CodeContests, AlphaCode's own task. So it qualifies AlphaCode's
conclusion that model quality is the lever, rather than replicating it.
The note also records that "larger models have higher slopes". Figure 6
reads the other way within a family, the same shape shifted in log k,
and CodeContests gets the same fitted exponent (b = −0.11) at 8B and
70B. The two are reconcilable, since a shifted S-curve has a different
local slope at a given k, but neither paper measures the comparison the
other makes.

**[SOTA-353](../practices.d/SOTA-353.md) — a contrast, not evidence.** AlphaFold 3's confidence head,
trained against the metric it is scored on, keeps improving selection up
to 1,000 seeds. A general reward model applied to math stops at about
100 and then declines. Nothing here compares the two, but the contrast
is what [SOTA-353](../practices.d/SOTA-353.md)'s instruction to train the head against the real metric
predicts.

**Adoption, evidence or contradiction.** Evidence: C8 is a controlled
comparison on shared sample pools. The coverage curves (C1) are
measurement without a decision attached. The SWE-bench and cost
comparisons (C3, C7) set a bound against a point estimate and are not
evidence for any practice. Nothing in the record is contradicted. Two
practices ([SOTA-210](../practices.d/SOTA-210.md), [SOTA-280](../practices.d/SOTA-280.md)) and two conditions ([SOTA-284](../practices.d/SOTA-284.md), [SOTA-459](../practices.d/SOTA-459.md))
are sharpened.

## Limitations

- The four non-Lean tasks are scored with the benchmark's own grader as
  selector. Every coverage number on them is an upper bound on a deployed
  system's success, and the paper's comparisons with single-attempt
  systems do not say so
- One sample pool per configuration, and 128-problem subsets for GSM8K
  and MATH. No seeds, prompts or problem resamples are varied
- The power-law fits are in-sample, and no prediction is tested
- On answer-only tasks at 10⁴ samples, part of coverage may be lucky
  guessing, the more so for small models on short-answer problems
  (Pythia-160M at 57% on MATH). Validity was checked on GSM8K chains from
  one model only
- One reward model, an outcome model not trained on these generations.
  No trained verifier, process reward model or LLM judge
- FLOPs only, from a formula. Verification cost, latency and the
  shared-prefix savings argued for in §5 are not measured
- The SWE-bench temperature was tuned on test problems
- The abstract's "several hundred samples" disagrees with the body's
  "around 100"
- Of this note: Figure 7 and Figure 4 values were read off rendered
  plots and are approximate. Figure 8 was seen at low resolution. The
  other figures were not inspected beyond their extracted labels

## Open questions

- Does a verifier trained on the generator's own samples, or a process
  reward model, keep scaling past 100 samples where ArmoRM declined?
- What is `n@k` on CodeContests and SWE-bench when the selector is only
  the public tests, or tests the model writes? That is the deployable
  version of Figure 2
- Does the FLOP-matched size comparison survive under the selector that
  would be deployed? On MATH, coverage favours 8B, but majority vote
  stops at about 100 samples, which could flip the allocation
- Does the power law predict coverage at 10⁴ samples from a fit at 10²?
- How much of high-k coverage on MATH is guessing?
