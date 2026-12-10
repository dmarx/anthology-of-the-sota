---
status: Deferred
promote_when: >-
  A comparison, on the same model, task and behaviour metric, of a circuit
  found by patching backwards along paths with circuits found by patching
  whole activations and by an automated search, scored by the same
  faithfulness and adversarial completeness tests (SOTA-tmpgnxjk), by a
  group other than the method's authors, showing that separating direct from
  mediated effects changes which components are kept and that the circuit
  it keeps scores better. For the linear approximation, an agreement
  statistic against exact patching on more than one model and task, by site.
  What would not satisfy it: another circuit found by path patching and
  narrated, which is adoption (DP-005); or a scatter plot with no number.
consensus: unassessed
consensus_note: >-
  Two groups in the record trace circuits by patching along chosen paths:
  LIT-tmpoviwl, which introduced path patching, and LIT-tmpbjetx, whose edge
  effects hold intermediate nodes at their clean values and are computed by
  a linear approximation. Neither compares the method with another way of
  finding a circuit. The papers that measured the approximation's accuracy
  more fully (Kramár et al. 2024, Syed et al. 2023) are not held. Not
  assessed beyond these.
title: 'Find a circuit by patching backwards from the output along paths into chosen receivers, and check any linear approximation of the patching against exact patching'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-12-10'
source:
# LIT-tmpoviwl (IOI) defines path patching and uses it to trace a 26-head
# circuit from the logits back, class by class; it also records where path
# patching misses interactions inside a class. LIT-tmpbjetx (Sparse Feature
# Circuits) carries the idea to edges between SAE features, linearised by
# attribution patching and integrated gradients, and holds the one check of
# that approximation against exact patching.
- LIT-tmpoviwl
- LIT-tmpbjetx
introduced_by:
# Path patching is introduced in IOI §3.1 and Appendix B (2022), as a
# generalisation of causal mediation analysis (Vig et al. 2020, not held).
- LIT-tmpoviwl
implementations:
- github.com/redwoodresearch/Easy-Transformer
- github.com/saprmarks/feature-circuits
summary: >-
  Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), with Marks et al. (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md).
  Patching a component's output only along its direct paths into chosen
  receivers, with every other component frozen, separates its direct effect
  from its effect through later components, and lets a circuit be traced
  from the logits back one class at a time. With thousands of nodes, a
  first-order approximation scores every edge at the cost of a backward
  pass, but it underestimated the layer-0 MLP and early residual stream on
  Pythia-70M, where integrated gradients did better. A method, not compared
  with another; the check is one scatter plot on 30 inputs.
---
<!-- inactive-ok-file: SOTA-tmpgnxjk, SOTA-tmpj7z8l, SOTA-tmpjh40z — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpx9tka: Find a circuit by patching backwards from the output along paths into chosen receivers, and check any linear approximation of the patching against exact patching

## What to do

To find which components carry a behaviour, measured by a metric such as
the logit difference between the right answer and a distractor:

1. **Build a counterfactual input for each task input** that keeps its
   form and removes the information the behaviour needs (IOI replaces the
   two names with three unrelated ones).
2. **Start at the output.** For each component, patch its output from the
   counterfactual run **only along its direct paths into the receiver**
   (the final residual stream, for the logits), with every other component
   of its kind frozen to the clean run, and record how the metric moves.
   That is its direct effect. Patching the whole activation instead mixes
   the direct effect with everything it does through later components.
3. **Step back one receiver at a time.** Take the components found, make
   their queries, keys or values the receivers, and repeat. Characterize
   each newly found group by a test of its hypothesised function before
   stepping back again.
4. **Where interactions inside a group matter, patch the group as a whole**
   and let later components recompute, since path patching freezes the
   interactions it is designed to remove.
5. **With too many nodes to patch one at a time** (SAE features at every
   position), score nodes and edges with a linear approximation of the
   same intervention: attribution patching, or integrated gradients where
   it underestimates. **Before trusting it on a new model, compare it with
   exact patching on a sample of nodes, by site.**

## Why

**Path patching separates what whole-activation patching mixes.**
[LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md) introduced the method "to differentiate indirect effect (where
the influence of a component is mediated by another head) from direct
effect" (§3.1). Appendix B gives it as four forward passes: the clean and
counterfactual runs, a run with one sender head patched and every other
head frozen to its clean output (MLPs and layer norms recomputed) to read
what the receivers would get, and a final clean run with only the
receivers set to that. Each effect is averaged over more than 200 input
pairs. Run into the logits at the final position, it picked out three
heads that raise the logit difference and two that lower it; run into
their queries, the four S-inhibition heads; into those heads' values and
keys, the induction and duplicate-token heads; into the induction heads'
keys, the previous-token heads (§3.1–§3.3, Appendices C and D). That is
the 26-head circuit for indirect object identification in GPT-2 small,
traced by the method alone. "We found that it was easiest to uncover the
circuit starting at the logits and working back step-by-step" (§3) is the
authors' report, not a comparison.

**On features, the same intervention scales by linearising it.**
[LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) defines an edge's weight as the effect on the metric of
setting the downstream node to its value when the upstream node is patched
and every node in between is held at its clean value (Appendix A.1), which
is path patching on a graph of SAE features and error terms. It cannot run
that exactly for every edge, so it uses a first-order expansion,
attribution patching, at "two forward and one backward pass" for all nodes
at once, or integrated gradients over ten interpolation steps, whose cost
grows with the steps and the graph's serial depth (§2, §3.1).

**The approximation fails where you would not guess.** Its check against
exact patching found attribution patching "generally quite good, but
sometimes underestimates the true IEs", with the layer-0 MLP and the early
residual stream as the exceptions, and integrated gradients "significantly
improves approximation quality" there (§3.1, Appendix H, Figure 25). The
check is one scatter plot per method on 30 inputs from one agreement task
on Pythia-70M, with no statistic, and the paper calls it consistent with
prior work it cites and the record does not hold. That is why step 5 says
to check on your own model rather than carry the site list over.

## Conditions

**Path patching misses redundancy.** Freezing every other head is what
removes mediated effects, and it also removes the heads that would step in.
IOI's first pass into the logits gave the eight backup name movers small
effects; they appeared only when the main name movers were knocked out and
path patching rerun (§3.4, Appendix F, Figure 15). For its signal
experiments the paper switched to patching whole classes, because "it is
not possible to ignore the interactions between heads inside a class (as
it is the case in path patching)" (Appendix A). Step 4 is there for this
reason, and a found circuit still needs the adversarial completeness test
of [SOTA-tmpgnxjk](SOTA-tmpgnxjk.md).

**No comparison with another method.** Neither paper finds the same
circuit another way and compares. Automated discovery methods and the
fuller studies of attribution patching's accuracy are not in the record.

**Which effects count is a threshold somebody chose.** IOI keeps heads with a
"significant" effect without stating a test or a cut-off, and names backup heads above a
2% effect, a threshold it calls arbitrary. Sparse Feature Circuits keeps
nodes and edges above thresholds chosen by hand, in part to keep
annotation manageable (§3.3). Report them.

**The counterfactual is a choice.** IOI's three-name sentences remove the
information the task needs; Sparse Feature Circuits patches between
inputs that differ in grammatical number, and zero-ablates where it has a
single input (§3.1). What a component's "effect" is depends on it, as it
does for knockouts ([SOTA-tmpj7z8l](SOTA-tmpj7z8l.md)).

**Characterizing what you found is a separate step.** Step 3's test of a
group's function is what [SOTA-tmpjh40z](SOTA-tmpjh40z.md) sets out for attention heads: a
pattern or a signature on synthetic inputs is a hypothesis, and the role in
the task is established by intervening in the task.

**Scope.** GPT-2 small heads on one templated task; Pythia-70M and
Gemma-2-2B features on four agreement structures. Single runs.

## Source

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md). Marks, Rager, Michaud, Belinkov, Bau and Mueller
(2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md), read as [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

## Known implementations

- github.com/redwoodresearch/Easy-Transformer (path patching)
- github.com/saprmarks/feature-circuits (linearised edge attribution)
