---
status: Deferred
promote_when: >-
  A study that scores the same circuits, on more than one model and task,
  under zero ablation, under the mean over the task's own inputs, under the
  mean over a distribution with the task's information removed, and under
  resampling from that distribution, and reports how far faithfulness,
  completeness and the set of components a discovery method selects move
  between them, with more than one draw of the inputs. It promotes the
  instruction if the zero-ablated scores are the ones that disagree with the
  rest, or vary most between draws. What would not satisfy it: another
  circuit paper that mean-ablates and says why, which is adoption (DP-005);
  or a comparison of ablations on sparse-autoencoder features alone, whose
  zero is already their off state.
consensus: unassessed
consensus_note: >-
  Two groups in the record mean-ablate when they score circuits:
  LIT-tmpoviwl, which argues for it, and LIT-tmpbjetx, which follows it for
  faithfulness. They disagree on the reference distribution: the first
  takes the mean over inputs with the task's information removed, the
  second over the task's own inputs. That is adoption of mean over zero,
  not a test of it (DP-005), and no comparison of ablation types is held.
  How far the field has settled on one has not been assessed here.
title: 'When knocking out a model component to score a circuit, replace it with its mean over a reference distribution you name beside every score, not with zero'
version: 1
tags:
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmpoviwl (IOI) states the argument against zero ablation and the
# reasons for its own reference distribution: three unrelated names, so the
# task's information is gone, averaged per template, so grammatical role is
# held. LIT-tmpbjetx (Sparse Feature Circuits) is the second group that
# mean-ablates for faithfulness, over the task's own inputs instead, and
# zero-ablates SAE features where it has a single input; it shows the
# choice of distribution is not settled.
- LIT-tmpoviwl
- LIT-tmpbjetx
introduced_by:
# The instruction, with its reason and its choice of distribution, is stated
# in IOI §2.1 (2022).
- LIT-tmpoviwl
implementations: []
summary: >-
  Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), with Marks et al. (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md).
  Zero is an arbitrary value for a component whose later readers may rely on
  its average output as a bias, and IOI reports that zero ablation gave
  "noisy results in practice", with no numbers. Replace the component with
  its mean over a stated reference distribution instead, and say which,
  because the two groups that do this chose different ones and every circuit
  score depends on it. Argued, not compared.
---
<!-- inactive-ok-file: SOTA-342, SOTA-tmpgnxjk — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpj7z8l: When knocking out a model component to score a circuit, replace it with its mean over a reference distribution you name beside every score, not with zero

## What to do

When a circuit is scored by knocking out the components outside it (or a
set inside it), and the components are dense units such as attention
heads, MLP outputs or neurons:

1. **Do not set them to zero.** Replace each with its mean activation over
   a reference distribution.
2. **Choose the distribution for the question you are asking, and write it
   down.** A distribution with the task's information removed, as IOI's
   three-name sentences remove which name is repeated, asks whether the
   circuit carries the task. The mean over the task's own inputs asks what
   the circuit adds to a model that knows it is doing the task but not
   which input it has.
3. **Hold the structure fixed while averaging.** Where a token position
   plays a different grammatical role in different templates, take the mean
   per template, or per position, so that only the information you mean to
   remove is averaged away.
4. **Name the distribution beside every score** it produced: faithfulness,
   completeness and any normalization against the fully ablated model.

## Why

**Zero is not "off" for a dense component.** [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), defining
knockouts for its circuit in GPT-2 small, says that deleting a node
zero-ablates it, that "0 is an arbitrary value", and that "subsequent nodes
might rely on the average activation value as an implicit bias term"
(§2.1). It reports that "we find zero ablation to lead to noisy results in
practice" and shows no comparison. A mean ablation removes the information
that varies over the reference distribution, such as which name a head
outputs, and keeps what is constant, such as the fact that it outputs a
name. That is the whole argument, and it is an argument rather than a
measurement.

**The reference distribution decides what was removed.** The same paper
rejects the mean over its own task sentences because "some information
constant in pIOI (e.g. the fact that a name is duplicated)" would survive
it, and averages instead over sentences with three unrelated names in the
same templates. It takes that mean per template, because a token
position's grammatical role varies across templates (§2.1). Every circuit
number in its §4 (the 87% faithfulness, the 3.09 greedy incompleteness)
is under this one ablation, and none is shown under another.

**A second group made the other choice.** [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) mean-ablates
everything outside its feature circuits "following Wang et al.", at
position-specific means, but over the task's own data. It reads the fully
ablated model as "the 'prior' performance of the model when it is given
information about the task, but not about specific inputs" (§3.2 and
footnote 2), and normalizes faithfulness against it. Its neuron skyline
mean-ablates neurons, and where it has a single input rather than a pair
it zero-ablates SAE features (§3.1, §4). So the two groups in the record
that mean-ablate disagree on over what, and neither compares the
alternatives.

## Conditions

**Nothing here measures the difference.** No paper the record holds scores
one circuit under zero, mean and resampled ablation side by side. The
"noisy results" is one sentence. This is filed `Deferred` because the
argument is sound and both groups act on it, not because anyone has shown
the size of the effect.

**Sparse-autoencoder features are a different case.** A feature's
activation is zero whenever it is inactive, so zero is its off state and
its mean is close to it. [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) zero-ablates features for SHIFT and
its single-input circuits, and nothing here says that is wrong. The
instruction is about dense units. The SAE error term is dense, so the
argument reaches it too, by inference; neither paper tests it.

**Mean ablation has its own failure.** Replacing many components at once
with their means can push the rest of the model onto inputs it never sees.
[SOTA-tmpgnxjk](SOTA-tmpgnxjk.md)'s conditions name this as one reading of the large
incompleteness IOI's greedy search found, which nobody has separated from a
missing mechanism. Resampling from the reference distribution is the usual
alternative and is not tested in either paper.

**Scores under different ablations do not compare.** IOI's faithfulness is
an absolute gap in logit difference under the task-free mean; Sparse
Feature Circuits' a ratio against the model ablated to the task mean. A
reader cannot convert one into the other, which is why step 4 is part of
the instruction.

**Scope.** One model in each paper with dense units knocked out (GPT-2
small heads; Pythia-70M and Gemma-2-2B for the feature work), templated
tasks, single runs.

## Related practices

[SOTA-tmpgnxjk](SOTA-tmpgnxjk.md) says to state the ablation beside every circuit score, and
this is the instruction about which ablation to state. [SOTA-342](SOTA-342.md) makes the
analogous point for a sparse autoencoder's fidelity, where zero-ablating
the residual stream flatters any reconstruction, and already asks that a
mean-ablation anchor name its distribution.

## Source

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md). Marks, Rager, Michaud, Belinkov, Bau and Mueller
(2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md), read as [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

## Known implementations

-
