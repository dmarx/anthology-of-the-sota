---
status: Proposed
promote_when: >-
  A measurement of what the audit changes: on more than one benchmark,
  systems ranked, or a selector's success rate measured, under the test
  suite as shipped and under the same suite after flaky, over-specific and
  under-specified tests were found against known-correct and hand-checked
  solutions and repaired or dropped, with the change in ranking or rate
  reported beside the defect counts. What would not satisfy it: another
  count of defects in another benchmark, which shows that suites are
  imperfect and says nothing about what auditing them buys; or a removal of
  flagged problems that leaves the conclusion unchanged and is reported as
  if it validated the audit.
consensus: emerging
consensus_note: >-
  Two groups with no authors in common ran code test suites against
  known-correct solutions and found defects: LIT-650 (2022), which built
  CodeContests' generated tests that way and hand-checked passing programs
  in three benchmarks, and LIT-tmp3tk47 (2024), which found flaky SWE-bench
  Lite suites and CodeContests reference solutions failing their own tests.
  Neither measures what auditing changes in a result. Curated re-releases
  of benchmarks exist and are not held; adoption, not evidence (DP-005).
title: 'Before using a test suite as a grader or a selector, run it repeatedly on known-correct solutions to find flaky and wrong tests, and hand-check a sample of passing solutions'
version: 1
tags:
- analysis-and-evaluation
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmp3tk47 (Large Language Monkeys) §4.2 and Appendix B: re-running
# SWE-bench Lite suites on gold patches finds 34 flaky issues, and running
# CodeContests tests on its reference solutions finds 35 of 122 problems
# where a correct solution fails. LIT-650 (AlphaCode) hand-checks passing
# programs (30% false positives on HumanEval) and builds CodeContests'
# extra tests by keeping only mutations on which thirty known-correct
# solutions agree, with the false-positive rate falling from 62% to 4%.
- LIT-tmp3tk47
- LIT-650
introduced_by:
# AlphaCode (2022) is the earliest in the record to check tests against
# known-correct solutions as a construction step, and to measure false
# positives by hand. Large Language Monkeys (2024) states the defects as a
# warning about using tests to select samples.
- LIT-650
implementations: []
summary: >-
  Brown et al. (2024), [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md), and Li et al. (2022), [LIT-650](../literature.d/LIT-650.md). Test
  suites err in both directions. Run on the dataset's own correct patches,
  34 of 300 SWE-bench Lite issues gave inconsistent verdicts; 35 of 122
  CodeContests problems with Python solutions had a reference solution that
  failed its tests. Hand-checked, 30% of HumanEval solutions that passed
  every test were wrong. Find the first two kinds by running the suite
  repeatedly on known-correct solutions, the third only by reading passes.
  The defects are measured; what auditing changes in a result is not.
---
<!-- inactive-ok-file: SOTA-tmpbng4l — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp5617a: Before using a test suite as a grader or a selector, run it repeatedly on known-correct solutions to find flaky and wrong tests, and hand-check a sample of passing solutions

## What to do

Before a test suite decides anything (a benchmark score, which of many
samples to keep, a reward), audit it:

1. **Run every problem's tests several times on solutions known to be
   correct** (the reference solutions, gold patches, or several independent
   correct programs). A test that fails a correct solution is wrong or
   over-specific. A suite whose verdict changes between runs on the same
   solution is flaky.
2. **Run it on more than one machine** if verdicts may depend on the
   environment, with dependencies pinned.
3. **Hand-check a sample of solutions that pass**, against the problem
   statement. Step 1 cannot find tests that are too weak, because a
   correct solution passes them; only a wrong solution that passes does.
4. **Fix, drop or flag** what the audit finds, and report the counts.
   Where a flaky suite has to stay, run it several times and take the
   majority verdict, and say so.
5. **Report the result with and without the flagged problems.**

## Why

**Flaky suites fail correct code.** Re-running SWE-bench Lite's test
suites on the same candidate, [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) found 34 of the 300 issues
(11.3%) gave inconsistent verdicts, and in 30 of them the dataset's own
gold patch was sometimes marked incorrect (§4.2.1, Appendix B.2). Some
flakiness depends on the candidate: two issues involve Python sets, whose
order is not fixed, so a correct patch that does not impose an order passes
on "lucky" runs only. One more issue was flaky on some machines and not
others, which the authors trace to unpinned dependency versions. They ran
the flaky suites 11 times and took a majority vote.

**Over-specific and malformed tests fail correct code.** On CodeContests,
the same paper ran each problem's tests on the correct solutions the
dataset provides: of 122 test-set problems with Python 3 solutions, 35
have a "correct" solution that fails (§4.2.2). Some problems accept several
correct outputs while the tests demand one, and some generated inputs
violate the problem's own input specification. Repeated sampling against
such tests is "rolling the dice" for a correct program that also emits the
particular outputs the tests expect.

**Weak tests pass wrong code, and only reading finds it.** [LIT-650](../literature.d/LIT-650.md)
hand-checked one passing solution on each of fifty problems its model
solved and found 30% false positives on HumanEval (7.77 tests per problem),
60% on APPS and 62% on CodeContests before its own test generation, as its
note records. Its fix ran through step 1: it generated extra tests by
mutating existing inputs, kept only those on which thirty known-correct
solutions agreed, and dropped problems with too few distinguishing tests,
and the false-positive rate on the resulting CodeContests (203.7 tests per
problem) was 4%.

**A grader's errors become the result.** Where the suite is the selector,
as in [SOTA-tmpbng4l](SOTA-tmpbng4l.md), every false positive is a wrong answer returned with
confidence, and more samples make more of them. Where it is the
benchmark's grader, a pass rate is a rate of passing these tests, which
[SOTA-210](SOTA-210.md) says a reader of pass@k should know.

## Conditions

**The audit's effect on a conclusion is not measured.** With the 34 flaky
issues removed, [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md)'s SWE-bench Lite comparison reads 54.14%
against 41.35% for the best single-attempt system, and with them included
56.00% against 43.00% (Figure 9): the same conclusion. That is one
comparison where removal did not matter, not evidence that it never does.
[LIT-650](../literature.d/LIT-650.md)'s fall from 62% to 4% mixes the agreement check with sixteen times
as many tests, so it does not isolate step 1 either.

**Known-correct solutions are not always to hand.** Step 1 needs them;
for new problems they have to be written or verified first, and a single
reference solution finds fewer wrong tests than several independent ones.

**The false-positive rates are small samples.** Fifty problems per
benchmark, one model's solutions, in 2022 ([LIT-650](../literature.d/LIT-650.md)). They measure the
suites as they were, not any published score.

**Code only.** Both papers audit program tests. The same logic applies to
any automatic grader with a reference (a proof checker is exact; an
answer matcher for mathematics can be wrong in either direction, and
[LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md) found one GSM8K reference answer wrong, Appendix E), but
nothing here measures that.

## Source

Brown et al. (2024), [LIT-tmp3tk47](../literature.d/LIT-tmp3tk47.md), read as [NOTE-tmpepyd0](../notes.d/NOTE-tmpepyd0.md). Li et al. (2022),
[LIT-650](../literature.d/LIT-650.md).

## Known implementations

-
