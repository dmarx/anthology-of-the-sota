---
status: Proposed
promote_when: >-
  A group other than the IOI authors, on another model or task, showing
  for some components that their knockout one at a time costs little, that
  their knockout together with the components that could stand in for them
  costs much more, and that the stand-ins change what they do when the
  first are removed (their direct effect on the output rises, as path
  patching after the knockout showed in IOI) rather than the joint
  knockout merely pushing the model off distribution. What would NOT meet
  it: another importance ranking from single knockouts, or a joint
  knockout that collapses the model with no evidence of what took over.
consensus: unreplicated
consensus_note: >-
  One group, one model, one task (LIT-tmpoviwl, GPT-2 small on indirect
  object identification, no seeds). The wider literature on compensation
  after ablation, under the name "self-repair" or the "hydra effect", is not
  in the record; LIT-862 mentions the hydra effect in a survey sentence.
  Michel et al. (2019), cited by IOI for redundant heads, is not in the
  record either. Nobody in the record disputes it. Read as of 2026-12.
title: 'Do not call a component unimportant because knocking it out alone changes little: knock out what could stand in for it, together, and measure again'
version: 1
tags:
- analysis-and-evaluation
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpoviwl (IOI) holds both cases: three name-mover heads whose joint
# knockout costs 5% because eight other heads take over, found by path
# patching after the knockout; and MLPs, of which only MLP0 matters one at
# a time while all after the first together reverse the answer.
- LIT-tmpoviwl
introduced_by:
# IOI (2022) states it for heads in §3.4 and builds it into its
# minimality test. Redundant heads are older (Michel et al. 2019, cited
# by IOI, not in the record); the instruction to test for stand-ins is
# IOI's.
- LIT-tmpoviwl
implementations: []
summary: >-
  Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md). In GPT-2 small on indirect object
  identification, knocking out all three heads that move the answer to the
  output cost 5% of the logit difference, because eight heads with small
  effects before the knockout took over, and one head that had written
  against the answer wrote for it. Each MLP after the first mattered little
  alone; all of them together turned a logit difference of 3.56 into −1.1.
  So a small single-knockout effect is not evidence that a component does
  little. One model, one task, no seeds.
---
<!-- inactive-ok-file: SOTA-tmpgnxjk, SOTA-tmpjhp18 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpfb42i: Do not call a component unimportant because knocking it out alone changes little: knock out what could stand in for it, together, and measure again

## What to do

Before concluding from an ablation that a head, an MLP, a layer or a
feature does little for a behaviour:

1. **Name what could stand in for it**: other components of the same kind
   that do the same job (heads in the same class, MLPs in the same range of
   layers), and anything whose effect on the output was small but
   in the same direction.
2. **Knock those out together with it**, and measure the behaviour again.
   A component's importance is the effect of removing it once its
   stand-ins are gone, not the effect of removing it alone.
3. **After a knockout, look again at what carries the behaviour.** Rerun
   the attribution (path patching, direct logit effect) on the knocked-out
   model. Components whose effect rose are the stand-ins; a component that
   changed sign is compensating.

Report the single and joint effects side by side, and say which set you
removed together.

## Why

**Three heads that carry the answer cost 5% when removed together.** In
GPT-2 small on indirect object identification, path patching from the
logits finds three name-mover heads (9.9, 10.0 and 9.6) that attend to
the indirect object and copy it into the logits ([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), §3.1). To
check for missed copies, the authors knocked all three out at once by mean
ablation, and "to our surprise, the circuit still worked (only 5% drop in
logit difference)" (§3.4). On a reading of single or even joint knockout
scores, the heads that do the task's final step look nearly dispensable.

**Something else took over, and only a second attribution shows it.**
Repeating the path-patching experiment on the knocked-out model found
heads with small direct effects before now carrying the answer; the
negative name mover 10.7 went from writing against the answer to writing
for it (Appendix F, Figure 15). The authors kept the eight heads above an
effect of 2%, a threshold they call arbitrary, as backup name movers. Four
behave like name movers, two copy both names, one prefers the subject and
one writes negatively.

**Their own importance shows only once their stand-ins are gone.** In the
minimality test each backup head's effect is measured with the main name
movers and the other backup heads already removed: removing head 11.2 then
moves the circuit's logit difference from 1.37 to 0.95, and the two
weakest, 11.9 and 9.0, from 0.45 to 0.41 with all name movers and both
negative heads removed (Appendix K, Figure 20). The knockout set was chosen
per head for this reason. [SOTA-tmpgnxjk](SOTA-tmpgnxjk.md) carries the same result as the
reason a circuit must be tested for completeness and not only for
necessity; this practice is the instruction for reading any single
component's effect.

**The same holds for MLPs, more sharply.** Knocking out one MLP at a time,
only MLP0 matters: it reverses the sign of the logit difference, and "the
other layers don't seem to play a big role when individually knocked
out". Knocking out every MLP after the first together takes the logit
difference from the model's 3.56 to −1.1, "a similar effect to the
knockout of MLP0 alone" (Appendix J, Figure 19). Eleven layers that each
look inessential are jointly as necessary as the one that does not.

## Conditions

**One model, one task, no seeds.** All of it is GPT-2 small on sentences
from 15 templates, scored by mean logit difference, with no variance
reported. GPT-2 small was trained with dropout, and the authors guess that
this is why it compensates; they do not test it. Their footnote 2 adds
that "it is unlikely that SGD would select for perfectly redundant
modules, but redundancy is more likely when analyzing a sub-distribution
of all of a model's training data or a subtask". How much compensation to
expect in another model, task or training recipe is unmeasured.

**A joint knockout can fail for the wrong reason.** Removing many
components at once pushes the remaining layers' inputs further from what
they saw in training. For the heads, IOI shows the compensation directly
(the stand-ins' direct effects rose). For the MLPs it shows only the
collapse: −1.1 after knocking out eleven MLP layers is consistent with
redundancy and equally with off-distribution damage, and nothing in the
paper separates the two. Step 3 is what distinguishes them; without it, a
large joint effect says the set matters and not which member does.

**Every number depends on the ablation.** IOI knocks out by the mean over a
three-name distribution taken per template, chosen to remove the task's
information (§2.1). Compensation under zero ablation or resampling is not
reported.

**What it does to readings of deletion.** Lad et al. ([LIT-417](../literature.d/LIT-417.md)) delete or
swap single middle layers of trained models and keep 72-95% of top-1
predictions; Sun et al. ([LIT-tmp5deos](../literature.d/LIT-tmp5deos.md)) skip blocks of middle layers of
frozen models and lose much less than at the ends. Results like these are
easily read as those layers doing little, and neither paper rules out
other layers taking over. The IOI heads are a counterexample at head
level: a component can carry a behaviour and still be removable at small
cost, because others take over. The depth-pruning practice [SOTA-tmpjhp18](SOTA-tmpjhp18.md)
says which block to cut and is not moved; what this changes is the
inference from "removable" to "unused". IOI tests heads and MLPs, not
whole layers.

## Source

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md).

## Known implementations

-
