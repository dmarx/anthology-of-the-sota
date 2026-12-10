---
status: Deferred
promote_when: >-
  A group other than the circuit's authors, on another model or task,
  deriving failure inputs from a circuit before running them, recording the
  predictions in advance, and comparing their hit rate with inputs found
  without the circuit at a matched search budget (by hand, or by an
  automated adversarial search), so that the circuit is shown to find
  failures a search would not, or to find them more cheaply. What would not
  satisfy it: another single adversarial example motivated by a circuit,
  which is the result already held; or failures found after the fact and
  then explained by the circuit.
consensus: unreplicated
consensus_note: >-
  One instance, in LIT-tmpoviwl, whose authors say a search without the
  circuit could have found it. The argument that interpretability should be
  judged by downstream use is Räuker et al. (2022), which is not held. Not
  assessed beyond this.
title: 'Test a circuit by predicting from it inputs that should break the behaviour, and run them beside a control that differs only in the predicted cause'
version: 1
tags:
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmpoviwl (IOI) §4.4 derives an adversarial input from its circuit's
# reliance on duplicate detection, runs it with a control, and reports a
# 23.4% failure rate against 0.4% for the control.
- LIT-tmpoviwl
introduced_by:
# The test is IOI's (2022), §4.4. The broader case for judging
# interpretability by downstream use is Räuker et al. (2022), not held.
- LIT-tmpoviwl
implementations: []
summary: >-
  Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md). GPT-2 small's indirect-object circuit
  tells S from IO by detecting which name is repeated, so the authors
  repeated IO in an extra sentence and the model preferred S 23.4% of the
  time, against 0.4% when the extra sentence repeated S and 0.7% on the
  original task. A prediction the circuit made and the model confirmed. One
  instance, which the authors say could have been found without the
  circuit, and the circuit did not fully account for it.
---
<!-- inactive-ok-file: SOTA-tmpgnxjk — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp2eio0: Test a circuit by predicting from it inputs that should break the behaviour, and run them beside a control that differs only in the predicted cause

## What to do

Once a circuit has been described as an algorithm, use the algorithm as a
hypothesis about where the model will fail:

1. **Read off what the algorithm relies on** that the task does not
   guarantee: a heuristic, a positional cue, a token identity.
2. **Construct inputs where that cue points the wrong way**, and write
   down the predicted effect before running them.
3. **Run a control** built the same way, with the same added text, in
   which the cue still points the right way, so that a drop cannot be put
   down to the edit itself.
4. **Report both against the original distribution**, and say which parts
   of the model's behaviour on the new inputs the circuit does not explain.

A hit is evidence that the circuit captures something the model really
uses. It is not evidence that the circuit is complete, which the tests of
[SOTA-tmpgnxjk](SOTA-tmpgnxjk.md) are for.

## Why

**The circuit predicted a failure, and the control isolated it.**
[LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md)'s circuit identifies the indirect object as the name that is
not repeated: duplicate-token and induction heads mark the repeated name,
and S-inhibition heads steer the name movers away from it (§3). So the
authors added a sentence repeating IO, as in "John and Mary went to the
store. Mary had a good day. John gave a bottle of milk to", from five
context-free sentence templates (§4.4, Appendix L). The model's logit
difference fell from 3.55 to 1.23, IO's probability from 0.49 to 0.36, and
it put S above IO on 23.4% of inputs against 0.7% on the original task.
The control repeated S instead, the same edit with the cue intact, and
gave 3.64 and 0.4% (Figure 8). The edit alone does not break the model;
repeating the wrong name does, as the circuit says it should.

**It is a test with an outcome the circuit did not choose.** Faithfulness
and completeness are scored on the distribution the circuit was found on.
A prediction on inputs the circuit was never fitted to can fail, and the
authors frame it as one way "to evaluate the knowledge gained by
interpretability work" (§4.4).

## Conditions

**One instance, and a simple one.** The authors say the examples "are
simple enough that they could have been found without our circuit with
enough effort" (§4.4). No search without the circuit was run, so there is
no measure of what the circuit added to finding it.

**The circuit did not fully explain its own prediction.** On the new
inputs the S-inhibition heads also attend to the second occurrence of IO,
a pattern absent from the distributions §3 analysed, and the authors say
they "do not have a full understanding of the mechanisms at play" (§4.4).
Report this kind of gap, as step 4 says, rather than count the hit as a
confirmation of the whole account.

**Scope.** GPT-2 small, one task, five added-sentence templates, means
over sampled inputs with no runs or intervals.

## Source

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md).

## Known implementations

-
